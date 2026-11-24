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


class BindingWorkflow(models.Model):
    _inherit = "fleetone.alertone.binding"

    def action_validate(self):
        require_manager(self.env)
        for r in self:
            require_company(r)
            r._lock_binding()
            r._check_users()
            if r.state == "active":
                raise ValidationError(_("Pause active bindings before revalidation."))
            try:
                r._source_contract()
                state = "validated"
                message = _(
                    "Source contract and configuration are ready. Preview before activation."
                )
            except (ValidationError, AccessError) as error:
                state = "draft"
                message = str(error)
            r.with_context(**internal_context()).write(
                {"state": state, "validation_message": message}
            )
        return True

    def _lock_binding(self):
        self.ensure_one()
        self.env.cr.execute(
            "SELECT pg_advisory_xact_lock(hashtext(%s),%s)",
            ("fleetone.alertone.binding", self.id),
        )
        self.invalidate_recordset()

    def _check_exclusive_scope(self, spec):
        family = spec.get("exclusive_group")
        if not family:
            return
        from odoo.fields import Domain

        others = self.search(
            [
                ("company_id", "=", self.company_id.id),
                ("state", "=", "active"),
                ("id", "!=", self.id),
                ("source_model", "=", self.source_model),
            ]
        )
        for other in others:
            if (
                json.loads(other.catalogue_id.spec_json).get("exclusive_group")
                != family
            ):
                continue
            domain = list(
                Domain.AND(
                    [
                        [("company_id", "=", self.company_id.id)],
                        self._safe_selector(),
                        other._safe_selector(),
                    ]
                )
            )
            if self._source_model_for_evaluator().search(domain, limit=1):
                raise ValidationError(
                    _(
                        "Selector overlaps active binding %s. Use mutually exclusive document/service categories."
                    )
                    % other.code
                )

    def action_pause(self):
        require_manager(self.env)
        for r in self:
            require_company(r)
            r._lock_binding()
            if r.alert_rule_id:
                r.alert_rule_id.with_context(**internal_context()).write(
                    {"active": False}
                )
            r.with_context(**internal_context()).write(
                {"state": "paused", "next_run_at": False}
            )
        return True

    def action_activate(self):
        require_manager(self.env)
        for r in self:
            require_company(r)
            r._lock_binding()
            r._check_users()
            if r.state != "validated":
                raise ValidationError(_("Validate the binding before activating it."))
            spec = r._source_contract()
            r._check_exclusive_scope(spec)
            r._prepare_alertone_rule()
            r.with_context(**internal_context()).write(
                {
                    "state": "active",
                    "activated_at": fields.Datetime.now(),
                    "activated_catalogue_digest": fingerprint(r.catalogue_id.spec_json),
                    "next_run_at": fields.Datetime.now(),
                    "cursor_id": 0,
                    "reconcile_cursor_id": 0,
                }
            )
        return True

    def action_preview(self):
        self.ensure_one()
        require_manager(self.env)
        require_company(self)
        self._source_contract()
        return self._execute_batch(preview=True)

    def action_run_now(self):
        self.ensure_one()
        require_manager(self.env)
        require_company(self)
        if self.state != "active":
            raise ValidationError(
                _("Activate the binding before evaluating live alerts.")
            )
        return self._execute_batch(preview=False)

    def action_view_alerts(self):
        self.ensure_one()
        require_company(self)
        return {
            "type": "ir.actions.act_window",
            "res_model": "alertone.alert",
            "view_mode": "list,form",
            "domain": [("fleetone_bridge_binding_id", "=", self.id)],
        }

    def action_view_runs(self):
        self.ensure_one()
        require_company(self)
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.alertone.run",
            "view_mode": "list,form",
            "domain": [("binding_id", "=", self.id)],
        }

    def action_open_alert_rule(self):
        self.ensure_one()
        require_manager(self.env)
        require_company(self)
        return {
            "type": "ir.actions.act_window",
            "res_model": "alertone.alert.rule",
            "res_id": self.alert_rule_id.id,
            "view_mode": "form",
        }
