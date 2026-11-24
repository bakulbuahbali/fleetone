



# -*- coding: utf-8 -*-
"""Trip navigation on the canonical Unit master."""

from odoo import fields, models, _


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_trip_count = fields.Integer(string="Trips", compute="_compute_fleetone_trip_stats")
    fleetone_active_trip_count = fields.Integer(string="Active Trips", compute="_compute_fleetone_trip_stats")
    fleetone_current_trip_id = fields.Many2one("fleetone.trip", string="Current Trip", compute="_compute_fleetone_trip_stats")

    def _compute_fleetone_trip_stats(self):
        Trip = self.env["fleetone.trip"]
        for vehicle in self:
            trips = Trip.search([("vehicle_id", "=", vehicle.id)], order="actual_start desc, planned_start desc, id desc")
            active = trips.filtered(lambda trip: trip.state == "en_route")
            vehicle.fleetone_trip_count = len(trips)
            vehicle.fleetone_active_trip_count = len(active)
            vehicle.fleetone_current_trip_id = active[:1]

    def action_open_fleetone_trips(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Unit Trips"), "res_model": "fleetone.trip", "view_mode": "list,form,kanban,calendar", "domain": [("vehicle_id", "=", self.id)], "context": {"default_vehicle_id": self.id, "default_company_id": self.company_id.id}}

    def action_open_fleetone_current_trip(self):
        self.ensure_one()
        if not self.fleetone_current_trip_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Current Trip"), "res_model": "fleetone.trip", "res_id": self.fleetone_current_trip_id.id, "view_mode": "form", "target": "current"}




