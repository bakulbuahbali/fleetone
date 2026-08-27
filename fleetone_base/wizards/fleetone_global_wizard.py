# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import AccessError, UserError


class FleetOneGlobalWizard(models.TransientModel):
    """Bounded FleetOne mass-maintenance utility for FleetOne Managers."""

    _name = "fleetone.global.wizard"
    _description = "FleetOne Global Wizard"

    name = fields.Char(default=lambda self: _("FleetOne Global Operation"), required=True)
    company_id = fields.Many2one("res.company", default=lambda self: self.env.company, required=True)
    operation = fields.Selection([
        ("activate_records", "Activate records"),
        ("deactivate_records", "Deactivate records"),
        ("assign_company", "Assign company"),
        ("call_model_method", "Call approved model method"),
    ], required=True, default="activate_records")
    model_id = fields.Many2one(
        "ir.model", string="Target Model", required=True,
        domain="[('model', 'ilike', 'fleetone.%')]",
    )
    limit = fields.Integer(default=0, help="0 means no limit.")
    include_inactive = fields.Boolean(default=True)
    dry_run = fields.Boolean(default=True)
    method_name = fields.Char(help="Must be explicitly allowlisted by the target model.")
    notes = fields.Text()

    def _require_manager(self):
        if not self.env.user.has_group("fleetone_base.group_fleetone_manager"):
            raise AccessError(_("Only FleetOne Managers may run the Global Wizard."))

    def _target_model_name(self):
        self.ensure_one()
        self._require_manager()
        model_name = self.model_id.model if self.model_id else False
        if not model_name or not model_name.startswith("fleetone.") or model_name not in self.env:
            raise UserError(_("Choose a registered FleetOne model."))
        return model_name

    def _get_target_recordset(self):
        self.ensure_one()
        Model = self.env[self._target_model_name()].with_context(active_test=False)
        domain = []
        if not self.include_inactive and "active" in Model._fields:
            domain.append(("active", "=", True))
        if "company_id" in Model._fields:
            domain.append(("company_id", "in", [False, self.company_id.id]))
        return Model.search(domain, limit=self.limit or None)

    def _notify(self, title, message, notif_type="success"):
        return {"type": "ir.actions.client", "tag": "display_notification", "params": {
            "title": title, "message": message, "type": notif_type, "sticky": False,
        }}

    def action_run(self):
        self.ensure_one()
        records = self._get_target_recordset()
        if not records:
            return self._notify(_("No Records"), _("No matching records were found."), "warning")
        if self.operation == "activate_records":
            return self._op_set_active(records, True)
        if self.operation == "deactivate_records":
            return self._op_set_active(records, False)
        if self.operation == "assign_company":
            return self._op_assign_company(records)
        if self.operation == "call_model_method":
            return self._op_call_method(records)
        raise UserError(_("Unsupported operation."))

    def _op_set_active(self, records, value):
        if "active" not in records._fields:
            raise UserError(_("The selected model has no Active field."))
        targets = records.filtered(lambda rec: bool(rec.active) != value)
        if self.dry_run:
            return self._notify(_("Dry Run"), _("Would update %s record(s).") % len(targets), "info")
        targets.write({"active": value})
        return self._notify(_("Done"), _("Updated %s record(s).") % len(targets))

    def _op_assign_company(self, records):
        if "company_id" not in records._fields:
            raise UserError(_("The selected model has no Company field."))
        targets = records.filtered(lambda rec: rec.company_id != self.company_id)
        if self.dry_run:
            return self._notify(_("Dry Run"), _("Would assign company on %s record(s).") % len(targets), "info")
        targets.write({"company_id": self.company_id.id})
        return self._notify(_("Done"), _("Assigned company on %s record(s).") % len(targets))

    def _op_call_method(self, records):
        method = (self.method_name or "").strip()
        if not method:
            raise UserError(_("Method Name is required."))
        allowlist = set()
        hook = getattr(records, "_fleetone_global_wizard_allowed_methods", None)
        if callable(hook):
            allowlist = set(hook() or [])
        if method not in allowlist:
            raise AccessError(_("Method '%s' is not approved for the Global Wizard.") % method)
        fn = getattr(records, method, None)
        if not callable(fn):
            raise UserError(_("Approved method '%s' is not callable.") % method)
        if self.dry_run:
            return self._notify(_("Dry Run"), _("Would call %s() on %s record(s).") % (method, len(records)), "info")
        fn()
        return self._notify(_("Done"), _("Called %s() on %s record(s).") % (method, len(records)))
