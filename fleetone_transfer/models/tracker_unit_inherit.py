
# -*- coding: utf-8 -*-
# Preserved compatibility bridge from the active FleetOne Transfer baseline.

from odoo import models


class FleetoneTrackerUnit(models.Model):
    _inherit = "fleetone.tracker.unit"

    def _prepare_transfer_bridge_payload(self):
        self.ensure_one()
        return {
            "tracker_unit_id": self.id,
            "vehicle_id": self.vehicle_id.id,
            "company_id": self.company_id.id if self.company_id else False,
            "current_location_id": self.current_location_id.id if self.current_location_id else False,
            "current_location_type": self.current_location_type,
            "current_location_code": self.current_location_code,
            "current_location_name": self.current_location_name,
            "current_partner_id": self.current_partner_id.id if self.current_partner_id else False,
            "current_start_datetime": self.current_start_datetime,
            "last_transfer_datetime": self.last_transfer_datetime,
            "last_transfer_note": self.last_transfer_note,
        }

