# -*- coding: utf-8 -*-
"""Owner-safe Tool Inventory navigation from canonical Unit."""
from odoo import fields, models, _


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_tool_inventory_count = fields.Integer(compute="_compute_fleetone_tool_inventory_count")

    def _compute_fleetone_tool_inventory_count(self):
        Tool = self.env["fleetone.tool.inventory"]
        for vehicle in self:
            vehicle.fleetone_tool_inventory_count = Tool.search_count([("current_vehicle_id", "=", vehicle.id)])

    def action_open_fleetone_tool_inventory(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Tool Inventory"), "res_model": "fleetone.tool.inventory", "view_mode": "list,form,kanban", "domain": [("current_vehicle_id", "=", self.id)]}
