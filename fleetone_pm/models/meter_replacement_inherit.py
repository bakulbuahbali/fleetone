# -*- coding: utf-8 -*-
"""PM continuity bridge for predecessor-owned Meter Replacement evidence."""

from odoo import fields, models, _

from .common import require_pm_manager, require_pm_viewer


class FleetOneMeterReplacement(models.Model):
    _inherit = "fleetone.meter.replacement"

    pm_schedule_count = fields.Integer(compute="_compute_pm_schedule_count")
    pm_continuity_note = fields.Char(compute="_compute_pm_schedule_count")

    def _compute_pm_schedule_count(self):
        schedule_model = self.env["fleetone.vehicle.pm.schedule"]
        for replacement in self:
            replacement.pm_schedule_count = schedule_model.search_count([("vehicle_id", "=", replacement.vehicle_id.id)])
            replacement.pm_continuity_note = _(
                "PM uses Meter lifetime/effective readings; no destructive threshold rewrite is required after replacement."
            )

    def action_open_pm_schedules(self):
        self.ensure_one(); require_pm_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit PM Schedules"),
            "res_model": "fleetone.vehicle.pm.schedule",
            "view_mode": "list,kanban,form",
            "domain": [("vehicle_id", "=", self.vehicle_id.id)],
        }

    def action_sync_pm_schedules(self):
        self.ensure_one(); require_pm_manager(self.env)
        schedules = self.env["fleetone.vehicle.pm.schedule"].search([("vehicle_id", "=", self.vehicle_id.id)])
        schedules._compute_current_snap()
        schedules._compute_next_due()
        schedules._compute_due_status()
        self.message_post(body=_(
            "PM continuity checked after Meter Replacement. FleetOne PM uses lifetime/effective Meter values, "
            "so schedule thresholds remain continuous without rewriting historical physical readings."
        ))
        return self.action_open_pm_schedules()

