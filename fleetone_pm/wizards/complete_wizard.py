# -*- coding: utf-8 -*-
"""Human-friendly PM completion wizard with service-level companion selection."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError

from ..models.common import require_pm_user


class FleetOnePMCompleteWizard(models.TransientModel):
    _name = "fleetone.pm.complete.wizard"
    _description = "Complete FleetOne Preventive Maintenance"

    schedule_id = fields.Many2one("fleetone.vehicle.pm.schedule", required=True, ondelete="cascade")
    vehicle_id = fields.Many2one("fleet.vehicle", related="schedule_id.vehicle_id", readonly=True)
    completion_date = fields.Date(required=True, default=fields.Date.context_today)
    actual_miles = fields.Float(digits=(16, 2))
    actual_hours = fields.Float(digits=(16, 2))
    actual_fuel = fields.Float(digits=(16, 2))
    actual_other = fields.Float(digits=(16, 2))
    include_service_package = fields.Boolean(default=True)
    line_ids = fields.One2many("fleetone.pm.complete.wizard.line", "wizard_id", string="PM Tasks")
    note = fields.Text()

    @api.model
    def default_get(self, fields_list):
        values = super().default_get(fields_list)
        schedule = self.env["fleetone.vehicle.pm.schedule"].browse(self.env.context.get("default_schedule_id")).exists()
        if schedule:
            schedule._compute_current_snap()
            values.update({
                "actual_miles": schedule.current_miles,
                "actual_hours": schedule.current_hours,
                "actual_fuel": schedule.current_fuel,
                "actual_other": schedule.current_other,
                "line_ids": [(0, 0, {"schedule_id": item.id, "include": True}) for item in schedule._service_level_companion_schedules()],
            })
        return values

    def action_complete(self):
        self.ensure_one(); require_pm_user(self.env)
        selected = self.line_ids.filtered("include").mapped("schedule_id") if self.include_service_package else self.schedule_id
        if self.schedule_id not in selected:
            selected |= self.schedule_id
        if not selected:
            raise UserError(_("Select at least one PM task to complete."))
        completion_model = self.env["fleetone.pm.completion"]
        created = completion_model
        for schedule in selected:
            created |= schedule._complete_with_values({
                "completion_date": self.completion_date,
                "actual_miles": self.actual_miles,
                "actual_hours": self.actual_hours,
                "actual_fuel": self.actual_fuel,
                "actual_other": self.actual_other,
                "source_model": "fleetone.vehicle.pm.schedule",
                "source_res_id": schedule.id,
                "source_reference": schedule.name,
                "note": self.note,
            })
        return {
            "type": "ir.actions.act_window",
            "name": _("PM Completion History"),
            "res_model": "fleetone.pm.completion",
            "view_mode": "list,form,pivot,graph",
            "domain": [("id", "in", created.ids)],
        }


class FleetOnePMCompleteWizardLine(models.TransientModel):
    _name = "fleetone.pm.complete.wizard.line"
    _description = "FleetOne PM Completion Task Selection"
    _order = "service_level, repair_code, id"

    wizard_id = fields.Many2one("fleetone.pm.complete.wizard", required=True, ondelete="cascade")
    include = fields.Boolean(default=True)
    schedule_id = fields.Many2one("fleetone.vehicle.pm.schedule", required=True, ondelete="cascade")
    repair_code = fields.Char(related="schedule_id.repair_code", readonly=True)
    service_level = fields.Integer(related="schedule_id.service_level", readonly=True)
    due_status = fields.Selection(related="schedule_id.due_status", readonly=True)
    data_quality_state = fields.Selection(related="schedule_id.data_quality_state", readonly=True)

    def action_open_schedule(self):
        self.ensure_one(); require_pm_user(self.env)
        return {"type": "ir.actions.act_window", "res_model": "fleetone.vehicle.pm.schedule", "res_id": self.schedule_id.id, "view_mode": "form", "target": "current"}

