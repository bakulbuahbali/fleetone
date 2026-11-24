
# -*- coding: utf-8 -*-
"""Exact active Mobile bridge contract plus Mobile evidence navigation."""

from odoo import fields, models, _


class FleetoneTrackerUnit(models.Model):
    _inherit = "fleetone.tracker.unit"

    fleetone_mobile_device_count = fields.Integer(compute="_compute_fleetone_mobile_counts")
    fleetone_mobile_gps_count = fields.Integer(compute="_compute_fleetone_mobile_counts")

    def _compute_fleetone_mobile_counts(self):
        Device = self.env["fleetone.mobile.device"]
        GPS = self.env["fleetone.mobile.gps"]
        for unit in self:
            unit.fleetone_mobile_device_count = Device.search_count([("tracker_unit_id", "=", unit.id)])
            unit.fleetone_mobile_gps_count = GPS.search_count([("tracker_unit_id", "=", unit.id)])

    def _prepare_mobile_bridge_payload(self):
        self.ensure_one()
        return {
            "tracker_unit_id": self.id,
            "vehicle_id": self.vehicle_id.id,
            "vehicle_name": self.vehicle_name,
            "vehicle_license_plate": self.vehicle_license_plate,
            "status": self.status,
            "current_location_name": self.current_location_name,
            "current_location_type": self.current_location_type,
            "current_duration_hours": self.current_duration_hours,
        }

    def action_open_fleetone_mobile_devices(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Mobile Devices"),
            "res_model": "fleetone.mobile.device", "view_mode": "list,form,kanban",
            "domain": [("tracker_unit_id", "=", self.id)],
        }

    def action_open_fleetone_mobile_gps(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Mobile GPS Evidence"),
            "res_model": "fleetone.mobile.gps", "view_mode": "list,form,pivot,graph",
            "domain": [("tracker_unit_id", "=", self.id)],
        }

