# -*- coding: utf-8 -*-
"""Original Tracker Unit Dashboard payload preserved exactly."""
from odoo import models, _
from .common import require_viewer


class FleetoneTrackerUnit(models.Model):
    _inherit = "fleetone.tracker.unit"

    def _prepare_dashboard_bridge_payload(self):
        self.ensure_one()
        return {
            "tracker_unit_id": self.id,
            "vehicle_id": self.vehicle_id.id,
            "company_id": self.company_id.id if self.company_id else False,
            "status": self.status,
            "current_location_type": self.current_location_type,
            "history_count": self.history_count,
            "current_duration_days": self.current_duration_days,
            "current_earned_amount": self.current_earned_amount,
        }

    def action_open_fleetone_dashboard(self):
        self.ensure_one(); require_viewer(self.env)
        return {"type":"ir.actions.client","name":_("FleetOne Dashboard"),"tag":"fleetone_dashboard.enterprise_dashboard","params":{"vehicle_id":self.vehicle_id.id if self.vehicle_id else False}}

