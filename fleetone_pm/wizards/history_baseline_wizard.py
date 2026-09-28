# -*- coding: utf-8 -*-
"""Establish the FleetWise last-service baseline without faking current work."""

from odoo import api, fields, models, _

from ..models.common import require_pm_user


class FleetOnePMHistoryBaselineWizard(models.TransientModel):
    _name = "fleetone.pm.history.baseline.wizard"
    _description = "FleetOne PM Last Service Baseline"

    schedule_id = fields.Many2one(
        "fleetone.vehicle.pm.schedule",
        required=True,
        ondelete="cascade",
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        related="schedule_id.vehicle_id",
        readonly=True,
    )
    last_service_date = fields.Date(
        string="Last Service Date",
        required=True,
        default=fields.Date.context_today,
    )
    last_service_miles = fields.Float(string="Miles / Km at Last Service", digits=(16, 2))
    last_service_hours = fields.Float(string="Hours at Last Service", digits=(16, 2))
    last_service_fuel = fields.Float(string="Cumulative Fuel at Last Service", digits=(16, 2))
    last_service_other = fields.Float(string="Other Meter at Last Service", digits=(16, 2))
    note = fields.Text(
        default=lambda self: _(
            "Historical baseline entered after PM schedule synchronization. "
            "This creates immutable evidence but does not represent a new service event performed today."
        )
    )

    @api.model
    def default_get(self, fields_list):
        values = super().default_get(fields_list)
        schedule = self.env["fleetone.vehicle.pm.schedule"].browse(
            self.env.context.get("default_schedule_id")
        ).exists()
        if schedule:
            schedule._compute_current_snap()
            values.update({
                "last_service_date": schedule.last_service_date or fields.Date.context_today(self),
                "last_service_miles": schedule.current_miles,
                "last_service_hours": schedule.current_hours,
                "last_service_fuel": schedule.current_fuel,
                "last_service_other": schedule.current_other,
            })
        return values

    def action_apply_baseline(self):
        self.ensure_one()
        require_pm_user(self.env)
        self.schedule_id._initialize_history_with_values({
            "completion_date": self.last_service_date,
            "actual_miles": self.last_service_miles,
            "actual_hours": self.last_service_hours,
            "actual_fuel": self.last_service_fuel,
            "actual_other": self.last_service_other,
            "source_model": "fleetone.vehicle.pm.schedule",
            "source_res_id": self.schedule_id.id,
            "source_reference": _("Initial PM history baseline — %s") % self.schedule_id.name,
            "note": self.note,
        })
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.vehicle.pm.schedule",
            "res_id": self.schedule_id.id,
            "view_mode": "form",
            "target": "current",
        }

