
# -*- coding: utf-8 -*-
"""Checkpoint mounted Tire distance whenever authoritative Meter evidence posts."""

from odoo import models


class FleetOneVehicleMeterLine(models.Model):
    _inherit = "fleetone.vehicle.meter.line"

    def action_post(self):
        result = super().action_post()
        posted = self.filtered(lambda line: line.state == "posted" and line.vehicle_id)
        for vehicle in posted.mapped("vehicle_id"):
            # Automatic mileage synchronization is system-owned evidence.
            # It must not fail merely because a Meter operator lacks Tire UI rights.
            self.env["fleetone.tire"].sudo().with_company(vehicle.company_id).checkpoint_vehicle_distance(
                vehicle,
                event_date=max(posted.filtered(lambda line: line.vehicle_id == vehicle).mapped("date"), default=False),
                source_reference="meter-reading",
            )
        return result

