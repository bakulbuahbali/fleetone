
# -*- coding: utf-8 -*-
"""Preview selected due findings as a stable repair handoff package."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

from ..models.common import require_tickler_user, require_tickler_viewer


class FleetOneTicklerRepairPackageWizard(models.TransientModel):
    _name = "fleetone.tickler.repair.package.wizard"
    _description = "FleetOne Tickler Repair Handoff Package"

    company_id = fields.Many2one("res.company", required=True, readonly=True)
    line_ids = fields.One2many("fleetone.tickler.repair.package.wizard.line", "wizard_id", string="Ticklers")
    selected_count = fields.Integer(compute="_compute_selected_count")

    @api.depends("line_ids.selected")
    def _compute_selected_count(self):
        for record in self:
            record.selected_count = len(record.line_ids.filtered("selected"))

    def action_select_all(self):
        self.ensure_one()
        require_tickler_viewer(self.env)
        self.line_ids.write({"selected": True})
        return self._reopen()

    def action_clear_all(self):
        self.ensure_one()
        require_tickler_viewer(self.env)
        self.line_ids.write({"selected": False})
        return self._reopen()

    def _reopen(self):
        return {
            "type": "ir.actions.act_window",
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "new",
        }

    def action_prepare_payload(self):
        self.ensure_one()
        require_tickler_user(self.env)
        selected = self.line_ids.filtered("selected").mapped("tickler_id")
        if not selected:
            raise UserError(_("Select at least one Tickler."))
        self.env.context  # explicit: no side effect or later-addon call occurs here.
        selected._create_event("repair_handoff", _("Tickler included in a prepared repair handoff package."))
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Repair Handoff Prepared"),
                "message": _("%s Tickler(s) are ready for the later corrective-work owner to consume through the documented bridge.") % len(selected),
                "type": "success",
                "sticky": False,
            },
        }


class FleetOneTicklerRepairPackageWizardLine(models.TransientModel):
    _name = "fleetone.tickler.repair.package.wizard.line"
    _description = "FleetOne Tickler Repair Handoff Line"
    _order = "due_date, tickler_id"

    wizard_id = fields.Many2one("fleetone.tickler.repair.package.wizard", required=True, ondelete="cascade")
    selected = fields.Boolean(default=True)
    tickler_id = fields.Many2one("fleetone.vehicle.tickler", required=True, ondelete="cascade")
    company_id = fields.Many2one(related="tickler_id.company_id", store=True, readonly=True)
    vehicle_id = fields.Many2one(related="tickler_id.vehicle_id", readonly=True)
    repair_code_id = fields.Many2one(related="tickler_id.repair_code_id", readonly=True)
    due_date = fields.Date(related="tickler_id.due_date", readonly=True)
    severity = fields.Selection(related="tickler_id.severity", readonly=True)
    status = fields.Selection(related="tickler_id.status", readonly=True)
    name = fields.Char(related="tickler_id.name", readonly=True)

    @api.constrains("wizard_id", "tickler_id")
    def _check_company(self):
        for record in self:
            if record.wizard_id.company_id != record.tickler_id.company_id:
                raise ValidationError(_("All repair handoff lines must belong to the package company."))

    def action_open_tickler(self):
        self.ensure_one()
        require_tickler_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.vehicle.tickler",
            "res_id": self.tickler_id.id,
            "view_mode": "form",
            "target": "current",
        }



