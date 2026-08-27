# -*- coding: utf-8 -*-
# Part of FleetOne (Odoo 19 CE). See LICENSE file for full copyright and licensing details.

from odoo import models


class FleetoneTrackerUnit(models.Model):
    _inherit = "fleetone.tracker.unit"

    def _prepare_mobile_bridge_payload(self):
        self.ensure_one()
        return {
            "tracker_unit_id": self.id,
            "vehicle_id": self.vehicle_id.id,
            "vehicle_name": self.vehicle_name,
            "vehicle_license_plate": self.vehicle_license_plate,
            "status": self.status,
            "current_location_name": self.current_location_name,
            "current_location_type": self.current_location_type,
            "current_duration_hours": self.current_duration_hours,
        }

    # =========================================================
    # FUTURE INTEGRATION HOOKS
    # =========================================================
    # Owning addon: fleetone_mobile
    # Add mobile DTO helpers, compact action bridge,
    # and mobile-specific summary fields here.