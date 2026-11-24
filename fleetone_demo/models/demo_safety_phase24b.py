# -*- coding: utf-8 -*-
"""Canonical Phase22 safety firewall preserved by Phase24B/25."""
from odoo import api, models, _
from odoo.exceptions import AccessError, ValidationError

PARAM_ALLOW_GENERATION = "fleetone_demo.allow_generation"
PARAM_ALLOW_DESTRUCTIVE = "fleetone_demo.allow_destructive_actions"
GROUP_DEMO_MANAGER = "fleetone_demo.group_demo_manager"
GROUP_SYSTEM = "base.group_system"
_TRUE_VALUES = {"1", "true", "yes", "on"}


class FleetOneDemoSafety(models.AbstractModel):
    _name = "fleetone.demo.safety"
    _description = "FleetOne Demo Safety Mode"

    @api.model
    def _parameter_enabled(self, key):
        value = self.env["ir.config_parameter"].sudo().get_param(key, "False")
        return str(value).strip().lower() in _TRUE_VALUES

    @api.model
    def generation_enabled(self):
        """Return the backend generation-latch value used by Generate/Rebuild."""
        return self._parameter_enabled(PARAM_ALLOW_GENERATION)

    @api.model
    def destructive_enabled(self):
        """Return the backend destructive-latch value used by Reset/Rebuild."""
        return self._parameter_enabled(PARAM_ALLOW_DESTRUCTIVE)

    @api.model
    def _is_system_administrator(self):
        return self.env.is_superuser() or self.env.user.has_group(GROUP_SYSTEM)

    @api.model
    def _is_demo_manager(self):
        return self.env.user.has_group(GROUP_DEMO_MANAGER)

    @api.model
    def require_control_authority(self):
        if self._is_system_administrator() or self._is_demo_manager():
            return True
        raise AccessError(
            _("FleetOne Demo requires System Administrator or Demo Manager authority.")
        )

    @api.model
    def require_generation_authority(self):
        self.require_control_authority()
        if not self.generation_enabled():
            raise ValidationError(
                _("Demo generation is disabled. A System Administrator must explicitly enable Demo Generation.")
            )
        return True

    @api.model
    def require_destructive_authority(self, *, rebuild=False):
        if not self._is_demo_manager():
            raise AccessError(
                _("Reset/Rebuild requires explicit FleetOne Demo Manager membership.")
            )
        if not self.destructive_enabled():
            raise ValidationError(
                _("Demo destructive actions are disabled. A System Administrator must explicitly enable Reset/Rebuild.")
            )
        if rebuild and not self.generation_enabled():
            raise ValidationError(
                _("Rebuild also requires Demo Generation to be explicitly enabled.")
            )
        return True

    @api.model
    def create_demo_company(self, values):
        """Create the Demo Company without Partner Autocomplete/IAP enrichment.

        Odoo 19 partner_autocomplete calls company ``iap_enrich_auto()`` from
        ``res.company.create()`` unless the standard ``install_demo`` context is
        active.  FleetOne Demo uses that public context only for its own Demo
        Company and marks the optional enrichment flag complete so a later
        automatic pass cannot turn dataset generation into an outbound call.
        """
        self.require_generation_authority()
        vals = dict(values or {})
        self.assert_safe_email(vals.get("email"))
        company = self.env["res.company"].with_context(install_demo=True).create(vals)
        if "iap_enrich_auto_done" in company._fields and not company.iap_enrich_auto_done:
            company.write({"iap_enrich_auto_done": True})
        return company

    @api.model
    def assert_safe_email(self, email):
        if not email:
            return True
        normalized = str(email).strip().lower()
        if "@" not in normalized or not normalized.endswith("@example.invalid"):
            raise ValidationError(
                _("Demo email addresses must use the reserved example.invalid domain.")
            )
        return True

    @api.model
    def assert_no_real_credential(self, value, label="credential"):
        if value not in (False, None, ""):
            raise ValidationError(
                _("Real or synthetic transport %s is forbidden in FleetOne Demo.") % label
            )
        return True

    @api.model
    def assert_shared_config_write_allowed(self, key):
        if key not in {PARAM_ALLOW_GENERATION, PARAM_ALLOW_DESTRUCTIVE}:
            raise AccessError(
                _("FleetOne Demo may not mutate predecessor/shared configuration: %s") % key
            )
        return True

    @api.model
    def assert_demo_company_owned(self, dataset):
        dataset.ensure_one()
        if not dataset.demo_company_id:
            raise ValidationError(_("Dataset has no exact Demo Company identity."))
        if dataset.foundation_id:
            # A bound reusable Foundation is the canonical ownership/provenance
            # proof for its Demo Company.  Enterprise datasets deliberately
            # reference that Company; they do not acquire delete ownership.
            # Do not make destructive-path admission depend on a duplicate
            # Dataset registry projection that may legitimately be absent after
            # reconciliation/migration.
            self.env["fleetone.demo.foundation.service"].assert_dataset_binding(dataset)
            if dataset.foundation_id.company_id != dataset.demo_company_id:
                raise ValidationError(_("Foundation Company binding drift detected."))

            company_rows = self.env["fleetone.demo.record"].search([
                ("dataset_id", "=", dataset.id),
                ("registry_state", "=", "active"),
                ("model_name", "=", "res.company"),
                ("record_id", "=", dataset.demo_company_id.id),
            ])
            # Multiple active registry rows may legitimately project the same
            # reusable Foundation Company under different deterministic logical
            # keys (for example Foundation and Enterprise adoption evidence).
            # Cardinality is therefore not ownership ambiguity: the Foundation
            # binding is canonical.  Every Dataset-local projection must remain
            # non-destructive reference_only evidence.
            if company_rows.filtered(lambda row: row.ownership_type != "reference_only"):
                raise ValidationError(_("Foundation-backed Demo Company must remain reference-only for this Dataset."))
            return True

        rows = self.env["fleetone.demo.record"].search([
            ("dataset_id", "=", dataset.id),
            ("registry_state", "=", "active"),
            ("ownership_type", "=", "created_owned"),
            ("model_name", "=", "res.company"),
            ("record_id", "=", dataset.demo_company_id.id),
        ])
        if len(rows) != 1:
            raise ValidationError(
                _("Demo Company ownership must be proven by one exact active registry row.")
            )
        return True

    # Compatibility aliases retained for earlier prepared layers.
    @api.model
    def assert_generation_allowed(self):
        return self.require_generation_authority()

    @api.model
    def assert_destructive_allowed(self):
        return self.require_destructive_authority()

    @api.model
    def assert_manager(self):
        if not self._is_demo_manager():
            raise AccessError(_("FleetOne Demo Manager access is required."))
        return True
