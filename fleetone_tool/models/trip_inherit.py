# -*- coding: utf-8 -*-
from odoo import fields, models, _


class FleetOneTrip(models.Model):
    _inherit = "fleetone.trip"

    tool_assignment_count = fields.Integer(compute="_compute_fleetone_tool_assignment_count")

    def _compute_fleetone_tool_assignment_count(self):
        ToolAssignment = self.env["fleetone.tool.assignment"]
        for trip in self:
            trip.tool_assignment_count = ToolAssignment.search_count([("trip_id", "=", trip.id)])

    def action_open_fleetone_tool_assignments(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Trip Tool Assignments"),
            "res_model": "fleetone.tool.assignment", "view_mode": "list,form,kanban,calendar",
            "domain": [("trip_id", "=", self.id)],
            "context": {
                "default_trip_id": self.id, "default_vehicle_id": self.vehicle_id.id,
                "default_driver_id": self.driver_id.id, "default_employee_id": self.employee_id.id,
                "default_operational_assignment_id": self.assignment_id.id if self.assignment_id else False,
                "default_company_id": self.company_id.id,
            },
        }
