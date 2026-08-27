# -*- coding: utf-8 -*-
"""Immutable normalized telemetry evidence. GPS data does not mutate Tracker transfers."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

from .common import internal_context, is_internal_operation, require_viewer, source_action


class FleetOneIntegrationTelemetryMessage(models.Model):
    _name = "fleetone.integration.telemetry.message"
    _description = "FleetOne Integration Telemetry Message"
    _order = "message_time desc, id desc"

    event_id = fields.Many2one("fleetone.integration.event", required=True, ondelete="restrict", index=True, readonly=True)
    company_id = fields.Many2one(related="event_id.company_id", store=True, index=True, readonly=True)
    device_id = fields.Many2one("fleetone.integration.telemetry.device", required=True, ondelete="restrict", index=True, readonly=True)
    external_event_id = fields.Char(index=True, readonly=True)
    message_time = fields.Datetime(required=True, index=True, readonly=True)
    received_at = fields.Datetime(required=True, default=fields.Datetime.now, index=True, readonly=True)
    latitude = fields.Float(digits=(10,7), readonly=True)
    longitude = fields.Float(digits=(10,7), readonly=True)
    speed_kph = fields.Float(digits=(12,3), readonly=True)
    heading = fields.Float(digits=(8,3), readonly=True)
    odometer = fields.Float(digits=(16,4), readonly=True)
    engine_hours = fields.Float(digits=(16,4), readonly=True)
    fuel_level = fields.Float(digits=(12,4), readonly=True)
    ignition = fields.Boolean(readonly=True)
    tracker_unit_id = fields.Many2one("fleetone.tracker.unit", readonly=True, ondelete="set null", index=True)
    vehicle_id = fields.Many2one("fleet.vehicle", readonly=True, ondelete="set null", index=True)
    meter_reading_id = fields.Many2one("fleetone.vehicle.meter.line", readonly=True, ondelete="set null", index=True)
    raw_payload_json = fields.Text(readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_operation(self.env):
            raise AccessError(_("Telemetry evidence is created only by the Integration ingestion engine."))
        return super().create(vals_list)

    def write(self, vals):
        if not is_internal_operation(self.env):
            raise AccessError(_("Telemetry Messages are immutable evidence."))
        return super().write(vals)

    def _internal_write(self, vals):
        return self.sudo().with_context(**internal_context()).write(vals)

    def unlink(self):
        raise AccessError(_("Telemetry Messages are immutable evidence."))

    @api.constrains("latitude","longitude","speed_kph","heading","odometer","engine_hours","fuel_level")
    def _check_ranges(self):
        for rec in self:
            if rec.latitude < -90 or rec.latitude > 90 or rec.longitude < -180 or rec.longitude > 180:
                raise ValidationError(_("Telemetry coordinates are outside valid latitude/longitude ranges."))
            if rec.speed_kph < 0 or rec.odometer < 0 or rec.engine_hours < 0 or rec.fuel_level < 0:
                raise ValidationError(_("Telemetry speed, odometer, engine hours, and fuel level cannot be negative."))
            if rec.heading < 0 or rec.heading > 360:
                raise ValidationError(_("Telemetry heading must be between 0 and 360 degrees."))

    def action_open_event(self):
        self.ensure_one(); require_viewer(self.env); return source_action("fleetone.integration.event",self.event_id.id,_("Integration Event"))
    def action_open_device(self):
        self.ensure_one(); require_viewer(self.env); return source_action("fleetone.integration.telemetry.device",self.device_id.id,_("Telemetry Device"))
    def action_open_unit(self):
        self.ensure_one(); require_viewer(self.env); return source_action("fleet.vehicle",self.vehicle_id.id if self.vehicle_id else False,_("Unit"))
    def action_open_meter_reading(self):
        self.ensure_one(); require_viewer(self.env); return source_action("fleetone.vehicle.meter.line",self.meter_reading_id.id if self.meter_reading_id else False,_("Meter Reading"))
