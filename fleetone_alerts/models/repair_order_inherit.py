# -*- coding: utf-8 -*-
"""Alert navigation on Repair Orders."""

from odoo import fields, models, _

from .common import require_alert_viewer


class FleetOneRepairOrder(models.Model):
    _inherit = "fleetone.repair.order"

    fleetone_alert_count = fields.Integer(
        string="Alerts",
        compute="_compute_fleetone_alert_count",
    )

    def _compute_fleetone_alert_count(self):
        Event = self.env["fleetone.alert.event"]
        for repair_order in self:
            repair_order.fleetone_alert_count = Event.search_count(
                [
                    ("source_model", "=", repair_order._name),
                    ("source_res_id", "=", repair_order.id),
                ]
            )

    def action_open_fleetone_alerts(self):
        self.ensure_one()
        require_alert_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Repair Alerts"),
            "res_model": "fleetone.alert.event",
            "view_mode": "list,form,kanban",
            "domain": [
                ("source_model", "=", self._name),
                ("source_res_id", "=", self.id),
            ],
        }

