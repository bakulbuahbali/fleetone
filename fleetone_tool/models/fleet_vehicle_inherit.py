# -*- coding: utf-8 -*-
"""Unit-level Tool Assignment and Tool Kit navigation."""
from odoo import fields, models, _


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

    fleetone_tool_assignment_count = fields.Integer(compute="_compute_fleetone_tool_stats")
    fleetone_tool_kit_count = fields.Integer(compute="_compute_fleetone_tool_stats")

    def _compute_fleetone_tool_stats(self):
        Assignment = self.env["fleetone.tool.assignment"]
        Kit = self.env["fleetone.tool.kit"]
        for vehicle in self:
            vehicle.fleetone_tool_assignment_count = Assignment.search_count([("vehicle_id", "=", vehicle.id)])
            vehicle.fleetone_tool_kit_count = Kit.search_count([("vehicle_id", "=", vehicle.id), ("active", "=", True)])

    def action_open_fleetone_tool_assignments(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Unit Tool Assignments"),
            "res_model": "fleetone.tool.assignment", "view_mode": "list,form,kanban,calendar,pivot,graph",
            "domain": [("vehicle_id", "=", self.id)],
            "context": {"default_vehicle_id": self.id, "default_company_id": self.company_id.id},
        }

    def action_open_fleetone_tool_kits(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Unit Tool Kits"),
            "res_model": "fleetone.tool.kit", "view_mode": "list,form",
            "domain": [("vehicle_id", "=", self.id)],
            "context": {"default_owner_type": "vehicle", "default_vehicle_id": self.id, "default_company_id": self.company_id.id},
        }

    def action_open_fleetone_tool_quick_issue(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Quick Issue Tools"),
            "res_model": "fleetone.tool.quick.issue.wizard", "view_mode": "form", "target": "new",
            "context": {"default_vehicle_id": self.id, "default_company_id": self.company_id.id},
        }
