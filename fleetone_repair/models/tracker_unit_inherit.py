

# -*- coding: utf-8 -*-
from odoo import models

class FleetoneTrackerUnit(models.Model):
    _inherit = "fleetone.tracker.unit"

    def _prepare_repair_bridge_payload(self):
        self.ensure_one()
        return {
            "tracker_unit_id": self.id,
            "vehicle_id": self.vehicle_id.id,
            "company_id": self.company_id.id if self.company_id else False,
            "status": self.status,
            "current_location_id": self.current_location_id.id if self.current_location_id else False,
            "current_location_type": self.current_location_type,
            "current_partner_id": self.current_partner_id.id if self.current_partner_id else False,
            "history_count": self.history_count,
        }


