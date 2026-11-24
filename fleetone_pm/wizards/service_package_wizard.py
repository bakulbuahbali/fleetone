# -*- coding: utf-8 -*-
"""Read-only service-package preview; the later Repair owner consumes the payload."""

from odoo import api, fields, models, _

from ..models.common import require_pm_viewer


class FleetOnePMServicePackageWizard(models.TransientModel):
    _name = "fleetone.pm.service.package.wizard"
    _description = "FleetOne PM Service Package Preview"

    schedule_id = fields.Many2one("fleetone.vehicle.pm.schedule", required=True, ondelete="cascade")
    vehicle_id = fields.Many2one("fleet.vehicle", related="schedule_id.vehicle_id", readonly=True)
    trigger_service_level = fields.Integer(related="schedule_id.service_level", readonly=True)
    line_ids = fields.One2many("fleetone.pm.service.package.wizard.line", "wizard_id", string="Included PM Tasks", readonly=True)
    bridge_note = fields.Text(
        readonly=True,
        default=lambda self: _(
            "This preview is the PM-owned service package. It deliberately does not create a Repair Order because fleetone_repair is a later addon. "
            "The future Repair owner can call get_service_package_payload() and complete_from_owner()."
        ),
    )

    @api.model
    def default_get(self, fields_list):
        values = super().default_get(fields_list)
        schedule = self.env["fleetone.vehicle.pm.schedule"].browse(self.env.context.get("default_schedule_id")).exists()
        if schedule:
            values["line_ids"] = [(0, 0, {"schedule_id": item.id}) for item in schedule._service_level_companion_schedules()]
        return values

    def action_open_completion(self):
        self.ensure_one(); require_pm_viewer(self.env)
        return self.schedule_id.action_open_complete_wizard()


class FleetOnePMServicePackageWizardLine(models.TransientModel):
    _name = "fleetone.pm.service.package.wizard.line"
    _description = "FleetOne PM Service Package Line"
    _order = "service_level, repair_code, id"

    wizard_id = fields.Many2one("fleetone.pm.service.package.wizard", required=True, ondelete="cascade")
    schedule_id = fields.Many2one("fleetone.vehicle.pm.schedule", required=True, ondelete="cascade")
    repair_code = fields.Char(related="schedule_id.repair_code", readonly=True, string='Repair Code Text')
    repair_code_id = fields.Many2one(related="schedule_id.repair_code_id", readonly=True)
    service_level = fields.Integer(related="schedule_id.service_level", readonly=True)
    due_status = fields.Selection(related="schedule_id.due_status", readonly=True)
    estimated_hours = fields.Float(related="schedule_id.repair_code_id.estimated_hours", readonly=True)
    cost_code_id = fields.Many2one(related="schedule_id.repair_code_id.cost_code_id", readonly=True)

    def action_open_schedule(self):
        self.ensure_one(); require_pm_viewer(self.env)
        return {"type": "ir.actions.act_window", "res_model": "fleetone.vehicle.pm.schedule", "res_id": self.schedule_id.id, "view_mode": "form", "target": "current"}
