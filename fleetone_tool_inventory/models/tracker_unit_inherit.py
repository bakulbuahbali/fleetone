# -*- coding: utf-8 -*-
"""Tool Inventory bridge on Tracker Unit without reclaiming #31 Assignment."""
from odoo import fields, models, _


class FleetOneTrackerUnit(models.Model):
    _inherit = "fleetone.tracker.unit"

    tool_inventory_count = fields.Integer(compute="_compute_tool_inventory_count")

    def _compute_tool_inventory_count(self):
        Tool = self.env["fleetone.tool.inventory"]
        for tracker in self:
            tracker.tool_inventory_count = Tool.search_count([("current_vehicle_id", "=", tracker.vehicle_id.id)]) if tracker.vehicle_id else 0

    def action_open_tool_inventory(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Unit Tool Inventory"), "res_model": "fleetone.tool.inventory", "view_mode": "list,form,kanban", "domain": [("current_vehicle_id", "=", self.vehicle_id.id)]}

    def _prepare_tool_inventory_bridge_payload(self):
        self.ensure_one()
        return {
            "tracker_unit_id": self.id,
            "vehicle_id": self.vehicle_id.id,
            "company_id": self.company_id.id if self.company_id else False,
            "status": self.status,
            "current_location_id": self.current_location_id.id if self.current_location_id else False,
            "tool_inventory_count": self.tool_inventory_count,
        }
