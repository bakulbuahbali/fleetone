



# -*- coding: utf-8 -*-
"""Trip consumer links on Assignment-owned operational records."""

from odoo import fields, models, _


class FleetOneAssignment(models.Model):
    _inherit = "fleetone.assignment"

    trip_ids = fields.One2many("fleetone.trip", "assignment_id", string="Trips", readonly=True)
    trip_count = fields.Integer(compute="_compute_trip_count")

    def _compute_trip_count(self):
        for assignment in self:
            assignment.trip_count = len(assignment.trip_ids)

    def action_view_trips(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Assignment Trips"), "res_model": "fleetone.trip", "view_mode": "list,form,kanban,calendar", "domain": [("assignment_id", "=", self.id)], "context": {"default_assignment_id": self.id, "default_company_id": self.company_id.id}}


class FleetOneAssignmentLine(models.Model):
    _inherit = "fleetone.assignment.line"

    trip_ids = fields.One2many("fleetone.trip", "assignment_line_id", string="Trips", readonly=True)
    trip_count = fields.Integer(compute="_compute_trip_count")

    def _compute_trip_count(self):
        for line in self:
            line.trip_count = len(line.trip_ids)

    def action_open_trips(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Assignment Line Trips"), "res_model": "fleetone.trip", "view_mode": "list,form", "domain": [("assignment_line_id", "=", self.id)], "context": {"default_assignment_id": self.assignment_id.id, "default_assignment_line_id": self.id}}




