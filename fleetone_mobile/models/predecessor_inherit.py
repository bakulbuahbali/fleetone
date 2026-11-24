
# -*- coding: utf-8 -*-
"""Read-only Mobile evidence navigation on predecessor-owned operational models."""

from odoo import fields, models, _


def _sync_count(record):
    return record.env["fleetone.mobile.sync"].search_count([
        ("source_model", "=", record._name), ("source_res_id", "=", record.id)
    ])


def _sync_action(record):
    return {
        "type": "ir.actions.act_window", "name": _("Mobile Sync Evidence"),
        "res_model": "fleetone.mobile.sync", "view_mode": "list,form,pivot,graph",
        "domain": [("source_model", "=", record._name), ("source_res_id", "=", record.id)],
    }


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_mobile_device_count = fields.Integer(compute="_compute_fleetone_mobile_counts")
    fleetone_mobile_gps_count = fields.Integer(compute="_compute_fleetone_mobile_counts")

    def _compute_fleetone_mobile_counts(self):
        Device = self.env["fleetone.mobile.device"]
        GPS = self.env["fleetone.mobile.gps"]
        for record in self:
            record.fleetone_mobile_device_count = Device.search_count([("vehicle_id", "=", record.id)])
            record.fleetone_mobile_gps_count = GPS.search_count([("vehicle_id", "=", record.id)])

    def action_open_fleetone_mobile_devices(self):
        self.ensure_one()
        return {"type":"ir.actions.act_window","name":_("Mobile Devices"),"res_model":"fleetone.mobile.device","view_mode":"list,form,kanban","domain":[("vehicle_id","=",self.id)]}

    def action_open_fleetone_mobile_gps(self):
        self.ensure_one()
        return {"type":"ir.actions.act_window","name":_("Mobile GPS Evidence"),"res_model":"fleetone.mobile.gps","view_mode":"list,form,pivot,graph","domain":[("vehicle_id","=",self.id)]}


class FleetOneDriver(models.Model):
    _inherit = "fleetone.driver"

    fleetone_mobile_device_count = fields.Integer(compute="_compute_fleetone_mobile_counts")
    fleetone_mobile_gps_count = fields.Integer(compute="_compute_fleetone_mobile_counts")

    def _compute_fleetone_mobile_counts(self):
        Device = self.env["fleetone.mobile.device"]
        GPS = self.env["fleetone.mobile.gps"]
        for record in self:
            record.fleetone_mobile_device_count = Device.search_count([("driver_id", "=", record.id)])
            record.fleetone_mobile_gps_count = GPS.search_count([("driver_id", "=", record.id)])

    def action_open_fleetone_mobile_devices(self):
        self.ensure_one()
        return {"type":"ir.actions.act_window","name":_("Mobile Devices"),"res_model":"fleetone.mobile.device","view_mode":"list,form,kanban","domain":[("driver_id","=",self.id)]}

    def action_open_fleetone_mobile_gps(self):
        self.ensure_one()
        return {"type":"ir.actions.act_window","name":_("Mobile GPS Evidence"),"res_model":"fleetone.mobile.gps","view_mode":"list,form,pivot,graph","domain":[("driver_id","=",self.id)]}


class FleetOneAssignment(models.Model):
    _inherit = "fleetone.assignment"
    fleetone_mobile_sync_count = fields.Integer(compute="_compute_fleetone_mobile_sync_count")

    def _compute_fleetone_mobile_sync_count(self):
        for record in self:
            record.fleetone_mobile_sync_count = _sync_count(record)

    def action_open_fleetone_mobile_sync(self):
        self.ensure_one()
        return _sync_action(self)


class FleetOneTrip(models.Model):
    _inherit = "fleetone.trip"
    fleetone_mobile_sync_count = fields.Integer(compute="_compute_fleetone_mobile_sync_count")

    def _compute_fleetone_mobile_sync_count(self):
        for record in self:
            record.fleetone_mobile_sync_count = _sync_count(record)

    def action_open_fleetone_mobile_sync(self):
        self.ensure_one()
        return _sync_action(self)


class FleetOneWorkshopAssignment(models.Model):
    _inherit = "fleetone.workshop.assignment"
    fleetone_mobile_sync_count = fields.Integer(compute="_compute_fleetone_mobile_sync_count")

    def _compute_fleetone_mobile_sync_count(self):
        for record in self:
            record.fleetone_mobile_sync_count = _sync_count(record)

    def action_open_fleetone_mobile_sync(self):
        self.ensure_one()
        return _sync_action(self)


class FleetOneAlertEvent(models.Model):
    _inherit = "fleetone.alert.event"
    fleetone_mobile_sync_count = fields.Integer(compute="_compute_fleetone_mobile_sync_count")

    def _compute_fleetone_mobile_sync_count(self):
        for record in self:
            record.fleetone_mobile_sync_count = _sync_count(record)

    def action_open_fleetone_mobile_sync(self):
        self.ensure_one()
        return _sync_action(self)

