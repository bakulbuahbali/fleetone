
# -*- coding: utf-8 -*-
"""FleetWise-friendly navigation from Fuel Tickets to mounted Tires.

Fuel Tickets already post authoritative Meter readings through fleetone_meter;
the Meter extension in this addon checkpoints Tire distance from those readings.
"""

from odoo import fields, models, _


class FleetOneFuelTicket(models.Model):
    _inherit = "fleetone.fuel.ticket"

    fleetone_mounted_tire_count = fields.Integer(compute="_compute_fleetone_mounted_tire_count")

    def _compute_fleetone_mounted_tire_count(self):
        Tire = self.env["fleetone.tire"]
        for ticket in self:
            ticket.fleetone_mounted_tire_count = Tire.search_count([
                ("vehicle_id", "=", ticket.vehicle_id.id), ("state", "=", "mounted")
            ]) if ticket.vehicle_id else 0

    def action_view_fleetone_mounted_tires(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Mounted Tires at Fuel Ticket Unit"),
            "res_model": "fleetone.tire", "view_mode": "list,form",
            "domain": [("vehicle_id", "=", self.vehicle_id.id), ("state", "=", "mounted")],
        }

