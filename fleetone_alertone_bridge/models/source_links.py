"""Read-only navigation from operational records to the user's visible AlertOne alerts."""

from odoo import fields, models, _
from odoo.exceptions import AccessError


def can_view_bridge(env):
    return env.su or env.user.has_group("fleetone_alertone_bridge.group_bridge_viewer")


class Vehicle(models.Model):
    _inherit = "fleet.vehicle"
    fleetone_alertone_count = fields.Integer(
        compute="_compute_fleetone_alertone_count", string="AlertOne Reminders"
    )

    def _compute_fleetone_alertone_count(self):
        for record in self:
            record.fleetone_alertone_count = (
                self.env["alertone.alert"].search_count(
                    [("fleetone_bridge_vehicle_id", "=", record.id)]
                )
                if can_view_bridge(self.env)
                else 0
            )

    def action_fleetone_alertone_reminders(self):
        self.ensure_one()
        self.check_access("read")
        if not can_view_bridge(self.env):
            raise AccessError(_("FleetOne Reminder Viewer is required."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Vehicle AlertOne Reminders"),
            "res_model": "alertone.alert",
            "view_mode": "list,form",
            "domain": [("fleetone_bridge_vehicle_id", "=", self.id)],
        }


class Trip(models.Model):
    _inherit = "fleetone.trip"
    fleetone_alertone_count = fields.Integer(
        compute="_compute_fleetone_alertone_count", string="AlertOne Reminders"
    )

    def _compute_fleetone_alertone_count(self):
        for record in self:
            record.fleetone_alertone_count = (
                self.env["alertone.alert"].search_count(
                    [
                        ("fleetone_bridge_binding_id", "!=", False),
                        ("res_model", "=", "fleetone.trip"),
                        ("res_id", "=", record.id),
                    ]
                )
                if can_view_bridge(self.env)
                else 0
            )

    def action_fleetone_alertone_reminders(self):
        self.ensure_one()
        self.check_access("read")
        if not can_view_bridge(self.env):
            raise AccessError(_("FleetOne Reminder Viewer is required."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Trip AlertOne Reminders"),
            "res_model": "alertone.alert",
            "view_mode": "list,form",
            "domain": [
                ("fleetone_bridge_binding_id", "!=", False),
                ("res_model", "=", "fleetone.trip"),
                ("res_id", "=", self.id),
            ],
        }
