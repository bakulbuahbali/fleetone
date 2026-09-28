# -*- coding: utf-8 -*-
"""Alert navigation on FleetOne Driver."""

from odoo import fields, models, _

from .common import require_alert_viewer


class FleetOneDriver(models.Model):
    _inherit = "fleetone.driver"

    fleetone_alert_count = fields.Integer(
        string="Alerts",
        compute="_compute_fleetone_alert_count",
    )
    fleetone_open_alert_count = fields.Integer(
        string="Open Alerts",
        compute="_compute_fleetone_alert_count",
    )

    def _compute_fleetone_alert_count(self):
        Event = self.env["fleetone.alert.event"]
        for driver in self:
            domain = [("driver_id", "=", driver.id)]
            driver.fleetone_alert_count = Event.search_count(domain)
            driver.fleetone_open_alert_count = Event.search_count(
                domain + [("state", "in", ("open", "acknowledged"))]
            )

    def action_open_fleetone_alerts(self):
        self.ensure_one()
        require_alert_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Driver Alerts"),
            "res_model": "fleetone.alert.event",
            "view_mode": "list,form,kanban",
            "domain": [("driver_id", "=", self.id)],
        }

