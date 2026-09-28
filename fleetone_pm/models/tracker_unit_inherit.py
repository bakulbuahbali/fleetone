# -*- coding: utf-8 -*-
"""Preserve the original PM bridge contract on Tracker Unit and add PM navigation."""

from odoo import fields, models, _

from .common import require_pm_viewer


class FleetoneTrackerUnit(models.Model):
    _inherit = "fleetone.tracker.unit"

    pm_due_count = fields.Integer(compute="_compute_pm_due_count")

    def _compute_pm_due_count(self):
        schedule_model = self.env["fleetone.vehicle.pm.schedule"]
        for tracker in self:
            tracker.pm_due_count = schedule_model.search_count([
                ("vehicle_id", "=", tracker.vehicle_id.id),
                ("due_status", "in", ["due_soon", "due", "overdue"]),
            ]) if tracker.vehicle_id else 0

    def _prepare_pm_bridge_payload(self):
        """Exact active-source bridge payload preserved for downstream compatibility."""
        self.ensure_one()
        return {
            "tracker_unit_id": self.id,
            "vehicle_id": self.vehicle_id.id,
            "company_id": self.company_id.id if self.company_id else False,
            "status": self.status,
            "tracker_enabled": self.tracker_enabled,
            "current_location_id": self.current_location_id.id if self.current_location_id else False,
            "current_location_type": self.current_location_type,
            "history_count": self.history_count,
        }

    def action_open_due_pm(self):
        self.ensure_one(); require_pm_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Due PM"),
            "res_model": "fleetone.vehicle.pm.schedule",
            "view_mode": "list,kanban,form",
            "domain": [("vehicle_id", "=", self.vehicle_id.id), ("due_status", "in", ["due_soon", "due", "overdue"])],
        }

