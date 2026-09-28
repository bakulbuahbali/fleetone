# -*- coding: utf-8 -*-
# Active predecessor contract preserved from the supplied FleetOne Alerts source.

from odoo import fields, models, _

from .common import require_alert_viewer


class FleetoneTrackerUnit(models.Model):
    _inherit = "fleetone.tracker.unit"

    fleetone_alert_count = fields.Integer(compute="_compute_fleetone_alert_count")
    fleetone_open_alert_count = fields.Integer(compute="_compute_fleetone_alert_count")

    def _compute_fleetone_alert_count(self):
        Event = self.env["fleetone.alert.event"]
        for unit in self:
            domain = [("tracker_unit_id", "=", unit.id)]
            unit.fleetone_alert_count = Event.search_count(domain)
            unit.fleetone_open_alert_count = Event.search_count(
                domain + [("state", "in", ("open", "acknowledged"))]
            )

    def _prepare_alerts_bridge_payload(self):
        self.ensure_one()
        return {
            "tracker_unit_id": self.id,
            "vehicle_id": self.vehicle_id.id,
            "company_id": self.company_id.id if self.company_id else False,
            "status": self.status,
            "tracker_enabled": self.tracker_enabled,
            "billing_enabled": self.billing_enabled,
            "current_location_id": self.current_location_id.id if self.current_location_id else False,
            "current_start_datetime": self.current_start_datetime,
            "last_transfer_datetime": self.last_transfer_datetime,
        }

    def action_open_fleetone_alerts(self):
        self.ensure_one()
        require_alert_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Tracker Alerts"),
            "res_model": "fleetone.alert.event",
            "view_mode": "list,form,kanban",
            "domain": [("tracker_unit_id", "=", self.id)],
        }

