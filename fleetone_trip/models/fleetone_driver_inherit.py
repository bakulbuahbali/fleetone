



# -*- coding: utf-8 -*-
"""Trip navigation on FleetOne Driver."""

from odoo import fields, models, _


class FleetOneDriver(models.Model):
    _inherit = "fleetone.driver"

    trip_count = fields.Integer(string="Trips", compute="_compute_trip_stats")
    active_trip_count = fields.Integer(string="Active Trips", compute="_compute_trip_stats")
    current_trip_id = fields.Many2one("fleetone.trip", compute="_compute_trip_stats")

    def _compute_trip_stats(self):
        Trip = self.env["fleetone.trip"]
        for driver in self:
            trips = Trip.search([("driver_id", "=", driver.id)], order="actual_start desc, planned_start desc, id desc")
            active = trips.filtered(lambda trip: trip.state == "en_route")
            driver.trip_count = len(trips)
            driver.active_trip_count = len(active)
            driver.current_trip_id = active[:1]

    def action_open_trips(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Driver Trips"), "res_model": "fleetone.trip", "view_mode": "list,form,kanban,calendar", "domain": [("driver_id", "=", self.id)], "context": {"default_driver_id": self.id, "default_company_id": self.company_id.id}}

    def action_open_current_trip(self):
        self.ensure_one()
        if not self.current_trip_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Current Trip"), "res_model": "fleetone.trip", "res_id": self.current_trip_id.id, "view_mode": "form", "target": "current"}




