# -*- coding: utf-8 -*-
"""Tracker bridge preserved exactly, with additive Compliance navigation."""
from odoo import fields, models, _
from .common import require_compliance_viewer


class FleetoneTrackerUnit(models.Model):
    _inherit = "fleetone.tracker.unit"

    compliance_task_count = fields.Integer(compute="_compute_compliance_bridge_stats")
    compliance_open_issue_count = fields.Integer(compute="_compute_compliance_bridge_stats")
    compliance_score = fields.Float(compute="_compute_compliance_bridge_stats")

    def _compute_compliance_bridge_stats(self):
        for rec in self:
            vehicle=rec.vehicle_id
            rec.compliance_task_count=vehicle.fleetone_compliance_task_count if vehicle else 0
            rec.compliance_open_issue_count=vehicle.fleetone_compliance_issue_count if vehicle else 0
            rec.compliance_score=vehicle.fleetone_compliance_score if vehicle else 0.0

    def _prepare_compliance_bridge_payload(self):
        self.ensure_one()
        return {
            "tracker_unit_id": self.id,
            "vehicle_id": self.vehicle_id.id,
            "company_id": self.company_id.id if self.company_id else False,
            "status": self.status,
            "tracker_enabled": self.tracker_enabled,
            "history_count": self.history_count,
            "current_location_id": self.current_location_id.id if self.current_location_id else False,
        }

    def action_open_fleetone_compliance_tasks(self):
        self.ensure_one(); require_compliance_viewer(self.env)
        if not self.vehicle_id:return False
        return self.vehicle_id.action_open_fleetone_compliance_tasks()

