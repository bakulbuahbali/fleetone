



# -*- coding: utf-8 -*-
"""Generic Trip manifest/load lines without pulling later logistics ownership backward."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import internal_context, is_internal_trip_operation, require_trip_user


class FleetOneTripLine(models.Model):
    _name = "fleetone.trip.line"
    _description = "FleetOne Trip Manifest Line"
    _order = "sequence, id"

    trip_id = fields.Many2one("fleetone.trip", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one(related="trip_id.company_id", store=True, readonly=True, index=True)
    sequence = fields.Integer(default=10)
    name = fields.Char(string="Manifest Item", required=True)
    partner_id = fields.Many2one("res.partner", string="Customer / Consignee", ondelete="restrict")
    external_reference = fields.Char(index=True)
    description = fields.Text()
    quantity = fields.Float(default=1.0)
    weight_kg = fields.Float(string="Weight (kg)")
    volume_m3 = fields.Float(string="Volume (m³)")
    state = fields.Selection(
        [("planned", "Planned"), ("loaded", "Loaded"), ("delivered", "Delivered"), ("cancelled", "Cancelled")],
        default="planned",
        required=True,
        readonly=True,
        copy=False,
        index=True,
    )
    loaded_at = fields.Datetime(readonly=True, copy=False)
    delivered_at = fields.Datetime(readonly=True, copy=False)
    note = fields.Text()

    @api.constrains("quantity", "weight_kg", "volume_m3")
    def _check_nonnegative_values(self):
        for line in self:
            if line.quantity < 0 or line.weight_kg < 0 or line.volume_m3 < 0:
                raise ValidationError(_("Manifest quantity, weight, and volume cannot be negative."))


    @api.constrains("trip_id", "partner_id")
    def _check_company_scope(self):
        for line in self:
            if line.partner_id and line.partner_id.company_id and line.partner_id.company_id != line.trip_id.company_id:
                raise ValidationError(_("Manifest Customer / Consignee must be shared or belong to the Trip company."))

    @api.model_create_multi
    def create(self, vals_list):
        require_trip_user(self.env)
        for vals in vals_list:
            trip = self.env["fleetone.trip"].browse(vals.get("trip_id")).exists()
            if not trip or trip.state in ("completed", "cancelled"):
                raise UserError(_("Manifest lines require a non-terminal Trip."))
            if vals.get("state", "planned") != "planned":
                raise AccessError(_("Manifest lines must be created in Planned status."))
        return super().create(vals_list)

    def write(self, vals):
        internal = is_internal_trip_operation(self.env)
        if not internal:
            require_trip_user(self.env)
            if {"state", "loaded_at", "delivered_at"}.intersection(vals):
                raise AccessError(_("Use the manifest lifecycle buttons instead of editing lifecycle fields directly."))
            if any(line.trip_id.state in ("completed", "cancelled") for line in self):
                raise AccessError(_("Manifest lines on terminal Trips are locked."))
        return super().write(vals)

    def _internal_write(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def action_mark_loaded(self):
        require_trip_user(self.env)
        for line in self:
            if line.state != "planned":
                continue
            if line.trip_id.state not in ("planned", "en_route"):
                raise UserError(_("A manifest item can be loaded only for a Planned or En Route Trip."))
            line._internal_write({"state": "loaded", "loaded_at": fields.Datetime.now()})
            line.trip_id._create_event("manifest", _("Manifest item loaded: %s") % line.display_name, line=line)
        return True

    def action_mark_delivered(self):
        require_trip_user(self.env)
        for line in self:
            if line.state != "loaded":
                raise UserError(_("Only Loaded manifest items can be marked Delivered."))
            line._internal_write({"state": "delivered", "delivered_at": fields.Datetime.now()})
            line.trip_id._create_event("manifest", _("Manifest item delivered: %s") % line.display_name, line=line)
        return True

    def action_cancel(self):
        require_trip_user(self.env)
        for line in self:
            if line.state == "delivered":
                raise UserError(_("Delivered manifest items cannot be cancelled."))
            line._internal_write({"state": "cancelled"})
        return True




