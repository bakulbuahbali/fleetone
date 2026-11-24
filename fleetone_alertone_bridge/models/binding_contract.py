"""Company-owned reminder configuration. Activation is a guarded business action."""

from ast import literal_eval
import json
import math
import pytz
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError
from ..services.policy import expression_paths, fingerprint
from ..adapters.requirements import SPECIAL_FIELDS
from .common import internal_context, is_internal, require_manager, require_company


class BindingSourceContract(models.Model):
    _inherit = "fleetone.alertone.binding"

    def _settings(self):
        self.ensure_one()
        return {
            name: self[name]
            for name in [
                "timezone",
                "date_basis",
                "lead_days",
                "soon_days",
                "sla_hours",
                "distance_margin",
                "hours_margin",
                "tread_margin",
                "age_days",
                "variance_percent",
            ]
        }

    def _safe_selector(self):
        self.ensure_one()
        if len(self.selector_domain or "[]") > 10000:
            raise ValidationError(_("Selector text exceeds the supported size."))
        try:
            domain = literal_eval(self.selector_domain or "[]")
        except (ValueError, SyntaxError) as error:
            raise ValidationError(
                _("Selector must be a literal Odoo domain.")
            ) from error
        if not isinstance(domain, (list, tuple)):
            raise ValidationError(_("Selector must be a domain list."))
        if len(domain) > 100:
            raise ValidationError(_("Use at most 100 selector tokens."))
        for token in domain:
            if isinstance(token, str):
                if token not in ("&", "|", "!"):
                    raise ValidationError(_("Unsupported domain operator."))
            elif (
                not isinstance(token, (list, tuple))
                or len(token) != 3
                or not isinstance(token[0], str)
                or "__" in token[0]
            ):
                raise ValidationError(_("Invalid selector leaf."))
            else:
                self._validate_path(token[0])
        domain = list(domain)
        points = [
            line.strip()
            for line in (self.service_point_values or "").splitlines()
            if line.strip()
        ]
        if points:
            if self.source_model != "fleetone.fluid.requirement":
                raise ValidationError(
                    _(
                        "Service point filters are only valid for Fluid Requirement reminders."
                    )
                )
            domain.append(("service_point", "in", points))
        for records in (self.license_type_ids, self.repair_code_ids):
            for linked in records:
                if linked.company_id and linked.company_id != self.company_id:
                    raise ValidationError(
                        _(
                            "Typed selectors must be shared or belong to the binding company."
                        )
                    )
        if self.license_type_ids:
            if self.source_model != "fleetone.unit.license":
                raise ValidationError(
                    _("License types are only valid for Unit License reminders.")
                )
            self.license_type_ids.check_access("read")
            domain.append(("license_type_id", "in", self.license_type_ids.ids))
        if self.repair_code_ids:
            if self.source_model != "fleetone.vehicle.pm.schedule":
                raise ValidationError(
                    _("Repair Code filters are only valid for PM Schedule reminders.")
                )
            self.repair_code_ids.check_access("read")
            domain.append(("repair_code_id", "in", self.repair_code_ids.ids))
        return domain

    def _validate_path(self, path):
        model = self.env[self.source_model]
        for pos, part in enumerate(path.split(".")):
            field = model._fields.get(part)
            if not field:
                raise ValidationError(
                    _("Missing source field: %s.%s") % (model._name, part)
                )
            if pos < len(path.split(".")) - 1:
                if field.type != "many2one":
                    raise ValidationError(
                        _("Only Many2one traversal is supported in source paths.")
                    )
                model = self.env[field.comodel_name]
        return field

    def _source_contract(self):
        self.ensure_one()
        for user in self.evaluator_id | self.assigned_user_id:
            if not user.active or user.share or self.company_id not in user.company_ids:
                raise ValidationError(
                    _(
                        "Evaluator/assignee is inactive or no longer allowed in this company."
                    )
                )
        if not self.assigned_user_id.has_group("alertone.group_alertone_user"):
            raise ValidationError(_("The assignee no longer has AlertOne User access."))
        if self.state == "active" and self.activated_catalogue_digest != fingerprint(
            self.catalogue_id.spec_json
        ):
            raise ValidationError(
                _(
                    "Catalogue definition changed. Pause, validate and activate the binding again."
                )
            )
        spec = json.loads(self.catalogue_id.spec_json)
        if spec["kind"] == "source_gap":
            raise ValidationError(spec["gap"])
        if self.source_model not in self.env:
            raise ValidationError(
                _("Source model is not installed: %s") % self.source_model
            )
        paths = (
            expression_paths(spec.get("where"))
            + spec.get("dates", [])
            + spec.get("cycle", [])
        )
        paths += [
            spec[k]
            for k in (
                "anchor",
                "fallback",
                "hold_until",
                "vehicle_path",
                "status_field",
            )
            if spec.get(k)
        ]
        paths += SPECIAL_FIELDS.get(spec["kind"], [])
        paths += spec.get("display_fields", [])
        if spec.get("exclude_di"):
            paths.append("di_finding")
        company_path = spec.get("company_path", "company_id")
        paths.append(company_path)
        for path in set(paths):
            self._validate_path(path)
        for path in spec.get("dates", []) + (
            [spec["anchor"]] if spec.get("anchor") else []
        ):
            if self._validate_path(path).type not in ("date", "datetime"):
                raise ValidationError(
                    _("A due/SLA anchor must be a Date or Datetime field: %s") % path
                )
        selector = self._safe_selector()
        if spec.get("selector_required") and not selector:
            raise ValidationError(
                _(
                    "This category requires a selector (document type / service point / Repair Code) to prevent duplicate category alerts."
                )
            )
        # Source reads execute as the selected evaluator, with one explicit company.
        model = (
            self.env[self.source_model]
            .with_user(self.evaluator_id)
            .with_context(
                allowed_company_ids=[self.company_id.id],
                active_test=False,
                tz=self.timezone,
            )
        )
        model.check_access("read")
        model.with_user(self.assigned_user_id).check_access("read")
        try:
            from odoo.fields import Domain

            scoped = list(
                Domain.AND(
                    [
                        [
                            (
                                spec.get("company_path", "company_id"),
                                "=",
                                self.company_id.id,
                            )
                        ],
                        selector,
                    ]
                )
            )
            model.search(scoped, limit=1)
        except (ValueError, TypeError) as error:
            raise ValidationError(
                _("Invalid selector for this source model: %s") % str(error)
            ) from error
        if not self.external_reminder_reviewed or not (self.overlap_note or "").strip():
            raise ValidationError(
                _(
                    "Review overlap with native/FleetOne reminders and enter a migration note before activation."
                )
            )
        if not self.channel_ids or any(
            c.code not in ("in_app", "popup", "email", "mail_activity") or not c.active
            for c in self.channel_ids
        ):
            raise ValidationError(
                _("Select active In-App, Popup, Email or Odoo Activity channels.")
            )
        return spec
