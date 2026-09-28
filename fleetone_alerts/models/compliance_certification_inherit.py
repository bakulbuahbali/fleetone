# -*- coding: utf-8 -*-
"""Alert navigation on Compliance Certificates.

Compliance #34 remains the lifecycle owner. Alerts #35 only provides monitoring
and navigation to alert evidence generated from certificate expiry signals.
"""

from odoo import fields, models, _

from .common import require_alert_viewer


class FleetOneComplianceCertification(models.Model):
    _inherit = "fleetone.compliance.certification"

    fleetone_alert_count = fields.Integer(
        string="Alerts",
        compute="_compute_fleetone_alert_count",
    )

    def _compute_fleetone_alert_count(self):
        Event = self.env["fleetone.alert.event"]
        for certification in self:
            certification.fleetone_alert_count = Event.search_count(
                [
                    ("source_model", "=", certification._name),
                    ("source_res_id", "=", certification.id),
                ]
            )

    def action_open_fleetone_alerts(self):
        self.ensure_one()
        require_alert_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Compliance Certificate Alerts"),
            "res_model": "fleetone.alert.event",
            "view_mode": "list,form,kanban",
            "domain": [
                ("source_model", "=", self._name),
                ("source_res_id", "=", self.id),
            ],
        }

