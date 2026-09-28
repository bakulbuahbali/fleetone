# -*- coding: utf-8 -*-
"""Trace native Odoo odometer entries created by FleetOne Meter."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError


_ODOMETER_INTERNAL_TOKEN = object()


class FleetVehicleOdometer(models.Model):
    _inherit = "fleet.vehicle.odometer"

    _fleetone_meter_reading_uniq = models.Constraint(
        "UNIQUE (fleetone_meter_reading_id)",
        "A FleetOne Meter Reading can create only one Odoo odometer entry.",
    )

    fleetone_meter_id = fields.Many2one(
        "fleetone.vehicle.meter", string="FleetOne Meter", readonly=True, ondelete="set null", index=True,
    )
    fleetone_meter_reading_id = fields.Many2one(
        "fleetone.vehicle.meter.line", string="FleetOne Meter Reading", readonly=True,
        ondelete="set null", index=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        linked = any(vals.get("fleetone_meter_reading_id") for vals in vals_list)
        if linked and not self.env.user.has_group("fleetone_meter.group_fleetone_meter_user"):
            raise UserError(_("FleetOne Meter access is required to create linked odometer evidence."))
        return super().create(vals_list)

    def write(self, vals):
        if any(rec.fleetone_meter_reading_id for rec in self) and set(vals) & {
            "date", "value", "vehicle_id", "fleetone_meter_id", "fleetone_meter_reading_id"
        }:
            if self.env.context.get("_fleetone_odometer_internal_token") is not _ODOMETER_INTERNAL_TOKEN:
                raise UserError(_(
                    "This Odoo odometer entry is controlled by FleetOne Meter. "
                    "Correct or void the linked FleetOne Meter Reading instead."
                ))
        return super().write(vals)

    def unlink(self):
        if any(rec.fleetone_meter_reading_id for rec in self):
            if self.env.context.get("_fleetone_odometer_internal_token") is not _ODOMETER_INTERNAL_TOKEN:
                raise UserError(_(
                    "This Odoo odometer entry is controlled by FleetOne Meter. "
                    "Void/reset the linked Meter Reading instead."
                ))
        return super().unlink()

    def fleetone_meter_unlink_linked(self):
        """Narrow internal deletion used only when its Meter Reading is voided/reset."""
        return self.with_context(_fleetone_odometer_internal_token=_ODOMETER_INTERNAL_TOKEN).unlink()

