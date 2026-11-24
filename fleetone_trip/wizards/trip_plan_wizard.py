



# -*- coding: utf-8 -*-
"""Human-friendly Trip planning wizard."""

from datetime import timedelta

from odoo import fields, models, _
from odoo.exceptions import ValidationError

from ..models.common import require_trip_user


class FleetOneTripPlanWizard(models.TransientModel):
    _name = "fleetone.trip.plan.wizard"
    _description = "Plan FleetOne Trip"

    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company)
    title = fields.Char(required=True)
    route_id = fields.Many2one("fleetone.trip.route", required=True, domain="[('active', '=', True), '|', ('company_id', '=', False), ('company_id', '=', company_id)]")
    assignment_id = fields.Many2one("fleetone.assignment", domain="[('company_id', '=', company_id), ('state', 'in', ('approved', 'active', 'on_hold'))]")
    assignment_line_id = fields.Many2one("fleetone.assignment.line", domain="[('assignment_id', '=', assignment_id)]")
    vehicle_id = fields.Many2one("fleet.vehicle", required=True, domain="[('company_id', '=', company_id), ('fleetone_unit_id', '!=', False)]")
    driver_id = fields.Many2one("fleetone.driver", required=True, domain="[('company_id', '=', company_id), ('active', '=', True), ('operational_eligible', '=', True)]")
    partner_id = fields.Many2one("res.partner")
    planned_start = fields.Datetime(required=True, default=fields.Datetime.now)
    planned_end = fields.Datetime()
    instructions = fields.Text()
    open_after_create = fields.Boolean(default=True)

    def action_create_trip(self):
        self.ensure_one()
        require_trip_user(self.env)
        if self.assignment_line_id:
            self.assignment_id = self.assignment_line_id.assignment_id
            self.vehicle_id = self.assignment_line_id.vehicle_id
            self.driver_id = self.assignment_line_id.driver_id
        route = self.route_id
        planned_end = self.planned_end
        if not planned_end and route.planned_duration_hours:
            planned_end = self.planned_start + timedelta(hours=route.planned_duration_hours)
        if planned_end and planned_end <= self.planned_start:
            raise ValidationError(_("Planned End must be later than Planned Start."))
        trip = self.env["fleetone.trip"].create({
            "title": self.title,
            "company_id": self.company_id.id,
            "route_id": route.id,
            "assignment_id": self.assignment_id.id if self.assignment_id else False,
            "assignment_line_id": self.assignment_line_id.id if self.assignment_line_id else False,
            "vehicle_id": self.vehicle_id.id,
            "driver_id": self.driver_id.id,
            "partner_id": self.partner_id.id if self.partner_id else False,
            "planned_start": self.planned_start,
            "planned_end": planned_end,
            "planned_distance": route.planned_distance,
            "origin_location_id": route.origin_location_id.id if route.origin_location_id else False,
            "destination_location_id": route.destination_location_id.id if route.destination_location_id else False,
            "require_pretrip_inspection": route.default_pretrip_required,
            "require_posttrip_inspection": route.default_posttrip_required,
            "late_tolerance_minutes": route.late_tolerance_minutes,
            "instructions": self.instructions,
        })
        trip._load_route_stops(replace=False)
        if not self.open_after_create:
            return {"type": "ir.actions.act_window_close"}
        return {"type": "ir.actions.act_window", "name": _("Trip"), "res_model": "fleetone.trip", "res_id": trip.id, "view_mode": "form", "target": "current"}




