



# -*- coding: utf-8 -*-
"""Stops embedded in reusable Trip Route templates."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneTripRouteStop(models.Model):
    _name = "fleetone.trip.route.stop"
    _description = "FleetOne Trip Route Stop"
    _order = "sequence, id"

    route_id = fields.Many2one("fleetone.trip.route", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one(related="route_id.company_id", store=True, readonly=True, index=True)
    sequence = fields.Integer(default=10)
    stop_type = fields.Selection(
        [("origin", "Origin"), ("waypoint", "Waypoint"), ("destination", "Destination")],
        default="waypoint",
        required=True,
        index=True,
    )
    name = fields.Char(required=True)
    location_id = fields.Many2one(
        "fleetone.location",
        ondelete="restrict",
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    partner_id = fields.Many2one("res.partner", ondelete="restrict")
    planned_offset_hours = fields.Float(help="Planned elapsed hours from Trip departure.")
    service_duration_minutes = fields.Integer(default=0)
    latitude = fields.Float(digits=(10, 6))
    longitude = fields.Float(digits=(10, 6))
    instructions = fields.Text()


    @api.constrains("route_id", "location_id", "partner_id")
    def _check_company_scope(self):
        for stop in self:
            company = stop.route_id.company_id
            if not company:
                continue
            if stop.location_id and stop.location_id.company_id and stop.location_id.company_id != company:
                raise ValidationError(_("Route Stop Location must be shared or belong to the Route company."))
            if stop.partner_id and stop.partner_id.company_id and stop.partner_id.company_id != company:
                raise ValidationError(_("Route Stop Partner must be shared or belong to the Route company."))

    @api.constrains("planned_offset_hours", "service_duration_minutes")
    def _check_nonnegative_values(self):
        for stop in self:
            if stop.planned_offset_hours < 0 or stop.service_duration_minutes < 0:
                raise ValidationError(_("Route Stop offset and service duration cannot be negative."))




