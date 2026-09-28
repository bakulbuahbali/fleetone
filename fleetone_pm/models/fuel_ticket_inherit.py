# -*- coding: utf-8 -*-
"""Non-invasive PM refresh after Fuel lifecycle changes.

PM fuel intervals only consume posted Fuel Tickets in a single configured UoM.
The hook never grants PM access to a Fuel-only operator and never blocks Fuel
posting when that operator is not a PM user.
"""

from odoo import models


class FleetOneFuelTicket(models.Model):
    _inherit = "fleetone.fuel.ticket"

    def _pm_refresh_if_authorized(self):
        if not self.env.user.has_group("fleetone_pm.group_fleetone_pm_viewer"):
            return True
        schedules = self.env["fleetone.vehicle.pm.schedule"].search([("vehicle_id", "in", self.mapped("vehicle_id").ids)])
        schedules._compute_current_snap()
        schedules._compute_due_status()
        return True

    def action_post(self):
        result = super().action_post()
        self._pm_refresh_if_authorized()
        return result

    def action_sync_stock_result(self):
        result = super().action_sync_stock_result()
        self._pm_refresh_if_authorized()
        return result

