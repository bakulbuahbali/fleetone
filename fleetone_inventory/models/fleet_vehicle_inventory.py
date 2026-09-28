# -*- coding: utf-8 -*-
"""Read-only inventory context on the canonical Odoo Fleet Unit master."""

from odoo import fields, models, _


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_inventory_move_count = fields.Integer(compute="_compute_fleetone_inventory_move_count")
    fleetone_inventory_note = fields.Text(
        string="Inventory Note",
        help="Unit-level note for future parts/repair consumption. Physical stock remains in Odoo Stock.",
    )

    def _compute_fleetone_inventory_move_count(self):
        Move = self.env["stock.move"]
        for rec in self:
            rec.fleetone_inventory_move_count = Move.search_count([
                ("fleetone_vehicle_id", "=", rec.id),
                ("state", "!=", "cancel"),
            ])

    def action_view_fleetone_inventory_moves(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit Inventory Moves"),
            "res_model": "stock.move",
            "view_mode": "list,form",
            "domain": [("fleetone_vehicle_id", "=", self.id)],
            "context": {"default_fleetone_vehicle_id": self.id},
        }

