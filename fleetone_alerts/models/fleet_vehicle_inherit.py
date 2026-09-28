# -*- coding: utf-8 -*-
"""Alert navigation on the canonical FleetOne Unit master."""

from odoo import fields, models, _

from .common import require_alert_viewer


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_alert_count = fields.Integer(
        string="Alerts",
        compute="_compute_fleetone_alert_counts",
    )
    fleetone_open_alert_count = fields.Integer(
        string="Open Alerts",
        compute="_compute_fleetone_alert_counts",
    )

    def _compute_fleetone_alert_counts(self):
        Event = self.env["fleetone.alert.event"]
        for vehicle in self:
            domain = [("vehicle_id", "=", vehicle.id)]
            vehicle.fleetone_alert_count = Event.search_count(domain)
            vehicle.fleetone_open_alert_count = Event.search_count(
                domain + [("state", "in", ("open", "acknowledged"))]
            )

    def action_open_fleetone_alerts(self):
        self.ensure_one()
        require_alert_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit Alerts"),
            "res_model": "fleetone.alert.event",
            "view_mode": "list,form,kanban",
            "domain": [("vehicle_id", "=", self.id)],
        }

