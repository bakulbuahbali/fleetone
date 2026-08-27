# -*- coding: utf-8 -*-
"""Violation provenance on Trip as promised by Trip #27 downstream contract."""

from odoo import fields, models, _


class FleetOneTrip(models.Model):
    _inherit = "fleetone.trip"

    violation_count = fields.Integer(compute="_compute_violation_count")

    def _compute_violation_count(self):
        Violation=self.env["fleetone.driver.violation"]
        for trip in self:
            trip.violation_count=Violation.search_count([("trip_id","=",trip.id)])

    def action_view_violations(self):
        self.ensure_one()
        return {
            "type":"ir.actions.act_window","name":_("Trip Violations"),"res_model":"fleetone.driver.violation",
            "view_mode":"list,form,kanban,calendar","domain":[("trip_id","=",self.id)],
            "context":{
                "default_trip_id":self.id,"default_company_id":self.company_id.id,
                "default_driver_id":self.driver_id.id if self.driver_id else False,
                "default_vehicle_id":self.vehicle_id.id if self.vehicle_id else False,
                "default_assignment_id":self.assignment_id.id if self.assignment_id else False,
                "default_assignment_line_id":self.assignment_line_id.id if self.assignment_line_id else False,
                "default_driver_assignment_id":self.driver_assignment_id.id if self.driver_assignment_id else False,
                "default_tracker_unit_id":self.tracker_unit_id.id if self.tracker_unit_id else False,
            },
        }
