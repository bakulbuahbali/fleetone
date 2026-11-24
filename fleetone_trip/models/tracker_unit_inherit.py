



# -*- coding: utf-8 -*-
"""Trip bridge on FleetOne Tracker Unit.

The pre-build `_prepare_trip_bridge_payload` API is preserved verbatim in field
semantics, then bounded Trip navigation is added without moving Tracker ownership.
"""

from odoo import fields, models, _


class FleetoneTrackerUnit(models.Model):
    _inherit = "fleetone.tracker.unit"

    trip_count = fields.Integer(string="Trips", compute="_compute_trip_stats")
    active_trip_count = fields.Integer(string="Active Trips", compute="_compute_trip_stats")
    latest_trip_id = fields.Many2one("fleetone.trip", string="Latest Trip", compute="_compute_trip_stats")

    def _compute_trip_stats(self):
        Trip = self.env["fleetone.trip"]
        for tracker in self:
            trips = Trip.search([("vehicle_id", "=", tracker.vehicle_id.id)], order="planned_start desc, id desc")
            tracker.trip_count = len(trips)
            tracker.active_trip_count = len(trips.filtered(lambda trip: trip.state == "en_route"))
            tracker.latest_trip_id = trips[:1]

    def _prepare_trip_bridge_payload(self):
        self.ensure_one()
        return {
            "tracker_unit_id": self.id,
            "vehicle_id": self.vehicle_id.id,
            "company_id": self.company_id.id if self.company_id else False,
            "current_location_id": self.current_location_id.id if self.current_location_id else False,
            "current_location_type": self.current_location_type,
            "current_location_code": self.current_location_code,
            "current_location_name": self.current_location_name,
            "current_start_datetime": self.current_start_datetime,
        }

    def action_open_trips(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Trips"), "res_model": "fleetone.trip", "view_mode": "list,form,kanban,calendar", "domain": [("vehicle_id", "=", self.vehicle_id.id)], "context": {"default_vehicle_id": self.vehicle_id.id, "default_company_id": self.company_id.id}}

    def action_open_latest_trip(self):
        self.ensure_one()
        if not self.latest_trip_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Latest Trip"), "res_model": "fleetone.trip", "res_id": self.latest_trip_id.id, "view_mode": "form", "target": "current"}




