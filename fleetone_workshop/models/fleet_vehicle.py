# -*- coding: utf-8 -*-
from odoo import fields, models, _


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_workshop_order_count = fields.Integer(compute="_compute_fleetone_workshop_order_count")
    fleetone_workshop_open_count = fields.Integer(compute="_compute_fleetone_workshop_order_count")

    def _compute_fleetone_workshop_order_count(self):
        Order = self.env["fleetone.workshop.order"]
        for rec in self:
            domain = [("vehicle_id", "=", rec.id)]
            rec.fleetone_workshop_order_count = Order.search_count(domain)
            rec.fleetone_workshop_open_count = Order.search_count(domain + [("state", "not in", ["done", "cancelled"])])

    def action_view_fleetone_workshop_orders(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Workshop History"),
            "res_model": "fleetone.workshop.order", "view_mode": "list,kanban,form",
            "domain": [("vehicle_id", "=", self.id)],
        }

