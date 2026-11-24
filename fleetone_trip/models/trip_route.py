



# -*- coding: utf-8 -*-
"""Reusable route templates for Trip planning."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class FleetOneTripRoute(models.Model):
    _name = "fleetone.trip.route"
    _description = "FleetOne Trip Route"
    _order = "code, name, id"

    name = fields.Char(required=True, index=True)
    code = fields.Char(required=True, index=True)
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        index=True,
        help="Leave empty to share the route across companies.",
    )
    active = fields.Boolean(default=True)
    origin_location_id = fields.Many2one(
        "fleetone.location",
        string="Origin",
        ondelete="restrict",
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    destination_location_id = fields.Many2one(
        "fleetone.location",
        string="Destination",
        ondelete="restrict",
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    planned_distance = fields.Float(string="Planned Distance", digits=(16, 3))
    planned_duration_hours = fields.Float(string="Planned Duration Hours")
    default_pretrip_required = fields.Boolean(default=True)
    default_posttrip_required = fields.Boolean(default=False)
    late_tolerance_minutes = fields.Integer(default=15)
    notes = fields.Text()
    stop_ids = fields.One2many("fleetone.trip.route.stop", "route_id", string="Route Stops", copy=True)
    trip_count = fields.Integer(compute="_compute_trip_count")

    _uniq_trip_route_code_company = models.Constraint(
        "UNIQUE(code, company_id)",
        "Trip Route code must be unique inside its company scope.",
    )
    _trip_route_distance_non_negative = models.Constraint(
        "CHECK(planned_distance >= 0)",
        "Planned Distance cannot be negative.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            vals["code"] = (vals.get("code") or "").strip().upper()
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        vals = dict(vals)
        if "code" in vals:
            vals["code"] = (vals.get("code") or "").strip().upper()
        if {"code", "company_id"}.intersection(vals):
            for route in self:
                if self.env["fleetone.trip"].search_count([("route_id", "=", route.id)]):
                    raise UserError(_("Referenced Trip Routes cannot change Code or Company. Archive them instead."))
        return super().write(vals)

    @api.constrains("code", "company_id")
    def _check_code_scope(self):
        for route in self:
            scope = [("company_id", "=", route.company_id.id)] if route.company_id else [("company_id", "=", False)]
            if self.search_count([("id", "!=", route.id), ("code", "=", route.code)] + scope):
                raise ValidationError(_("Trip Route code must be unique inside its company/shared scope."))

    @api.constrains("planned_distance", "planned_duration_hours", "late_tolerance_minutes")
    def _check_nonnegative_values(self):
        for route in self:
            if route.planned_distance < 0 or route.planned_duration_hours < 0 or route.late_tolerance_minutes < 0:
                raise ValidationError(_("Route distance, duration, and tolerance cannot be negative."))

    def _compute_trip_count(self):
        Trip = self.env["fleetone.trip"]
        for route in self:
            route.trip_count = Trip.search_count([("route_id", "=", route.id)])

    def action_open_trips(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Trips on Route"),
            "res_model": "fleetone.trip",
            "view_mode": "list,form,kanban,calendar",
            "domain": [("route_id", "=", self.id)],
            "context": {"default_route_id": self.id},
        }




