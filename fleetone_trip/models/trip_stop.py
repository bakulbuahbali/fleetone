



# -*- coding: utf-8 -*-
"""Operational Trip stops with explicit arrival/departure lifecycle."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import internal_context, is_internal_trip_operation, require_trip_user, require_trip_viewer


class FleetOneTripStop(models.Model):
    _name = "fleetone.trip.stop"
    _description = "FleetOne Trip Stop"
    _order = "trip_id, sequence, id"

    trip_id = fields.Many2one("fleetone.trip", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one(related="trip_id.company_id", store=True, readonly=True, index=True)
    route_stop_id = fields.Many2one("fleetone.trip.route.stop", ondelete="set null", index=True)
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
    latitude = fields.Float(digits=(10, 6))
    longitude = fields.Float(digits=(10, 6))
    planned_arrival = fields.Datetime(index=True)
    planned_departure = fields.Datetime(index=True)
    actual_arrival = fields.Datetime(readonly=True, copy=False, index=True)
    actual_departure = fields.Datetime(readonly=True, copy=False, index=True)
    state = fields.Selection(
        [("planned", "Planned"), ("arrived", "Arrived"), ("departed", "Departed"), ("skipped", "Skipped")],
        default="planned",
        required=True,
        readonly=True,
        copy=False,
        index=True,
    )
    instructions = fields.Text()
    note = fields.Text()
    skip_reason = fields.Text(readonly=True, copy=False)
    delay_minutes = fields.Float(compute="_compute_delay_minutes")

    @api.depends("planned_arrival", "actual_arrival")
    def _compute_delay_minutes(self):
        for stop in self:
            if stop.planned_arrival and stop.actual_arrival:
                stop.delay_minutes = max((stop.actual_arrival - stop.planned_arrival).total_seconds() / 60.0, 0.0)
            else:
                stop.delay_minutes = 0.0

    @api.constrains("planned_arrival", "planned_departure", "actual_arrival", "actual_departure")
    def _check_dates(self):
        for stop in self:
            if stop.planned_arrival and stop.planned_departure and stop.planned_departure < stop.planned_arrival:
                raise ValidationError(_("Planned Departure cannot be earlier than Planned Arrival."))
            if stop.actual_arrival and stop.actual_departure and stop.actual_departure < stop.actual_arrival:
                raise ValidationError(_("Actual Departure cannot be earlier than Actual Arrival."))


    @api.constrains("trip_id", "location_id", "partner_id")
    def _check_company_scope(self):
        for stop in self:
            company = stop.trip_id.company_id
            if stop.location_id and stop.location_id.company_id and stop.location_id.company_id != company:
                raise ValidationError(_("Stop Location must be shared or belong to the Trip company."))
            if stop.partner_id and stop.partner_id.company_id and stop.partner_id.company_id != company:
                raise ValidationError(_("Stop Partner must be shared or belong to the Trip company."))

    @api.model_create_multi
    def create(self, vals_list):
        require_trip_user(self.env)
        for vals in vals_list:
            trip = self.env["fleetone.trip"].browse(vals.get("trip_id")).exists()
            if not trip or trip.state in ("completed", "cancelled"):
                raise UserError(_("Stops require a non-terminal Trip."))
            if vals.get("state", "planned") != "planned":
                raise AccessError(_("Trip Stops must be created in Planned status."))
        return super().create(vals_list)

    def write(self, vals):
        internal = is_internal_trip_operation(self.env)
        if not internal:
            require_trip_user(self.env)
            if {"state", "actual_arrival", "actual_departure", "skip_reason"}.intersection(vals):
                raise AccessError(_("Use Arrive, Depart, or Skip actions instead of editing Stop lifecycle fields."))
            if any(stop.trip_id.state in ("completed", "cancelled") for stop in self):
                raise AccessError(_("Stops on terminal Trips are locked."))
        return super().write(vals)

    def unlink(self):
        require_trip_user(self.env)
        for stop in self:
            if stop.state != "planned" or stop.trip_id.state not in ("draft", "planned"):
                raise UserError(_("Only Planned stops on Draft/Planned Trips may be deleted."))
        return super().unlink()

    def _internal_write(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def action_arrive(self):
        require_trip_user(self.env)
        now = fields.Datetime.now()
        for stop in self:
            if stop.trip_id.state != "en_route":
                raise UserError(_("Stops can be arrived only while the Trip is En Route."))
            if stop.state != "planned":
                raise UserError(_("Only a Planned stop can be marked Arrived."))
            stop._internal_write({"state": "arrived", "actual_arrival": now})
            stop.trip_id._create_event("stop", _("Arrived at stop: %s") % stop.display_name, stop=stop)
        return True

    def action_depart(self):
        require_trip_user(self.env)
        now = fields.Datetime.now()
        for stop in self:
            if stop.trip_id.state != "en_route":
                raise UserError(_("Stops can be departed only while the Trip is En Route."))
            if stop.state != "arrived":
                raise UserError(_("Only an Arrived stop can be marked Departed."))
            stop._internal_write({"state": "departed", "actual_departure": now})
            stop.trip_id._create_event("stop", _("Departed stop: %s") % stop.display_name, stop=stop)
        return True

    def action_skip(self):
        self.ensure_one()
        require_trip_user(self.env)
        if self.trip_id.state != "en_route" or self.state != "planned":
            raise UserError(_("Only a Planned stop on an En Route Trip can be skipped."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Skip Trip Stop"),
            "res_model": "fleetone.trip.skip.stop.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_stop_id": self.id},
        }

    def action_open_trip(self):
        self.ensure_one()
        require_trip_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Trip"), "res_model": "fleetone.trip", "res_id": self.trip_id.id, "view_mode": "form", "target": "current"}




