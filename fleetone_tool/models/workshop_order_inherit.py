# -*- coding: utf-8 -*-
from odoo import fields, models, _


class FleetOneWorkshopOrder(models.Model):
    _inherit = "fleetone.workshop.order"

    tool_assignment_count = fields.Integer(compute="_compute_fleetone_tool_assignment_count")

    def _compute_fleetone_tool_assignment_count(self):
        ToolAssignment = self.env["fleetone.tool.assignment"]
        for order in self:
            order.tool_assignment_count = ToolAssignment.search_count([("workshop_order_id", "=", order.id)])

    def action_open_fleetone_tool_assignments(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Workshop Tool Assignments"),
            "res_model": "fleetone.tool.assignment", "view_mode": "list,form,kanban,calendar",
            "domain": [("workshop_order_id", "=", self.id)],
            "context": {"default_workshop_order_id": self.id, "default_vehicle_id": self.vehicle_id.id, "default_company_id": self.company_id.id},
        }
