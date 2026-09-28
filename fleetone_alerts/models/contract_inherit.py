# -*- coding: utf-8 -*-
"""Alert navigation on Enterprise Contracts."""

from odoo import fields, models, _

from .common import require_alert_viewer


class FleetOneContract(models.Model):
    _inherit = "fleetone.contract"

    fleetone_alert_count = fields.Integer(
        string="Alerts",
        compute="_compute_fleetone_alert_count",
    )

    def _compute_fleetone_alert_count(self):
        Event = self.env["fleetone.alert.event"]
        for contract in self:
            contract.fleetone_alert_count = Event.search_count(
                [
                    ("source_model", "=", contract._name),
                    ("source_res_id", "=", contract.id),
                ]
            )

    def action_open_fleetone_alerts(self):
        self.ensure_one()
        require_alert_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Contract Alerts"),
            "res_model": "fleetone.alert.event",
            "view_mode": "list,form,kanban",
            "domain": [
                ("source_model", "=", self._name),
                ("source_res_id", "=", self.id),
            ],
        }

