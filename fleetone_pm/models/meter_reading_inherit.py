# -*- coding: utf-8 -*-
"""Non-invasive PM notification hook after authoritative Meter lifecycle actions."""

from odoo import models


class FleetOneVehicleMeterLine(models.Model):
    _inherit = "fleetone.vehicle.meter.line"

    def _pm_refresh_if_authorized(self):
        if not self.env.user.has_group("fleetone_pm.group_fleetone_pm_viewer"):
            return True
        vehicles = self.mapped("vehicle_id")
        schedules = self.env["fleetone.vehicle.pm.schedule"].search([("vehicle_id", "in", vehicles.ids)])
        schedules._compute_current_snap()
        schedules._compute_due_status()
        return True

    def action_post(self):
        result = super().action_post()
        self._pm_refresh_if_authorized()
        return result

    def action_void(self):
        result = super().action_void()
        self._pm_refresh_if_authorized()
        return result

    def action_set_to_draft(self):
        result = super().action_set_to_draft()
        self._pm_refresh_if_authorized()
        return result

