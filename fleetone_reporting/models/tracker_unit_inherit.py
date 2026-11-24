
# -*- coding: utf-8 -*-
from odoo import models


class FleetoneTrackerUnit(models.Model):
    _inherit = "fleetone.tracker.unit"

    def _prepare_reporting_bridge_payload(self):
        """Preserve the original nine-key reporting payload for downstream compatibility."""
        self.ensure_one()
        return {
            "tracker_unit_id": self.id,
            "vehicle_id": self.vehicle_id.id,
            "company_id": self.company_id.id if self.company_id else False,
            "status": self.status,
            "current_location_type": self.current_location_type,
            "history_count": self.history_count,
            "tool_assignment_count": self.tool_assignment_count,
            "current_duration_hours": self.current_duration_hours,
            "current_earned_amount": self.current_earned_amount,
        }


