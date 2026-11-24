
# -*- coding: utf-8 -*-
"""Immutable GPS/heartbeat evidence from Mobile Devices; Tracker lifecycle remains owner."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

from .common import is_internal_mobile_operation


class FleetOneMobileGPS(models.Model):
    _name = "fleetone.mobile.gps"
    _description = "FleetOne Mobile GPS Evidence"
    _order = "recorded_at desc, id desc"

    name = fields.Char(required=True, readonly=True, copy=False, index=True)
    company_id = fields.Many2one("res.company", required=True, readonly=True, index=True)
    user_id = fields.Many2one("res.users", required=True, readonly=True, index=True)
    device_id = fields.Many2one("fleetone.mobile.device", required=True, ondelete="restrict", readonly=True, index=True)
    vehicle_id = fields.Many2one("fleet.vehicle", ondelete="set null", readonly=True, index=True)
    driver_id = fields.Many2one("fleetone.driver", ondelete="set null", readonly=True, index=True)
    tracker_unit_id = fields.Many2one("fleetone.tracker.unit", ondelete="set null", readonly=True, index=True)
    recorded_at = fields.Datetime(required=True, readonly=True, index=True)
    received_at = fields.Datetime(required=True, default=fields.Datetime.now, readonly=True, index=True)
    latitude = fields.Float(required=True, readonly=True, digits=(10, 7))
    longitude = fields.Float(required=True, readonly=True, digits=(10, 7))
    accuracy_m = fields.Float(readonly=True)
    speed_kph = fields.Float(readonly=True)
    heading_deg = fields.Float(readonly=True)
    battery_percent = fields.Float(readonly=True)
    heartbeat = fields.Boolean(default=False, readonly=True, index=True)
    note = fields.Char(readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_mobile_operation(self.env):
            raise AccessError(_("Mobile GPS evidence can only be created through the secured Mobile API."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Mobile GPS evidence is immutable."))

    def unlink(self):
        raise AccessError(_("Mobile GPS evidence is retained for auditability."))

    @api.constrains("company_id", "user_id", "device_id", "vehicle_id", "driver_id", "tracker_unit_id")
    def _check_scope(self):
        for record in self:
            if record.device_id.company_id != record.company_id or record.device_id.user_id != record.user_id:
                raise ValidationError(_("Mobile GPS Device/User/company scope is inconsistent."))
            for related, label in ((record.vehicle_id, _("Unit")), (record.driver_id, _("Driver")), (record.tracker_unit_id, _("Tracker Unit"))):
                if related and "company_id" in related._fields and related.company_id and related.company_id != record.company_id:
                    raise ValidationError(_("%s must belong to the GPS evidence company.") % label)

    @api.constrains("latitude", "longitude", "accuracy_m", "speed_kph", "heading_deg", "battery_percent")
    def _check_values(self):
        for record in self:
            if not -90 <= record.latitude <= 90 or not -180 <= record.longitude <= 180:
                raise ValidationError(_("GPS latitude/longitude are outside valid ranges."))
            if record.accuracy_m < 0 or record.speed_kph < 0:
                raise ValidationError(_("GPS accuracy and speed cannot be negative."))
            if record.heading_deg < 0 or record.heading_deg > 360:
                raise ValidationError(_("GPS heading must be between 0 and 360 degrees."))
            if record.battery_percent < 0 or record.battery_percent > 100:
                raise ValidationError(_("Battery percent must be between 0 and 100."))

