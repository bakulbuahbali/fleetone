# -*- coding: utf-8 -*-
"""Controlled creation of a missing/back-dated meter reading."""

from odoo import fields, models, _
from odoo.exceptions import AccessError, ValidationError


class FleetOneMeterCloseGapWizard(models.TransientModel):
    _name = "fleetone.meter.close.gap.wizard"
    _description = "FleetOne Close Meter Gap"

    meter_id = fields.Many2one("fleetone.vehicle.meter", required=True)
    reading_date = fields.Datetime(required=True, default=fields.Datetime.now)
    value = fields.Float(required=True, digits=(16, 4))
    reference = fields.Char()
    note = fields.Text(required=True)
    post_now = fields.Boolean(default=True)

    def action_confirm(self):
        self.ensure_one()
        if not self.env.user.has_group("fleetone_meter.group_fleetone_meter_user"):
            raise AccessError(_("FleetOne Meter User access is required."))
        if self.value < 0:
            raise ValidationError(_("Meter Reading value cannot be negative."))
        reading = self.env["fleetone.vehicle.meter.line"].create({
            "meter_id": self.meter_id.id,
            "date": self.reading_date,
            "value": self.value,
            "source": "adjustment",
            "reference": self.reference,
            "note": self.note,
        })
        if self.post_now:
            reading.action_post()
        return reading.action_open_record()

