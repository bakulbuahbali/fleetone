# -*- coding: utf-8 -*-
from odoo import fields, models, _


class FleetOneAssignment(models.Model):
    _inherit = "fleetone.assignment"

    tool_assignment_count = fields.Integer(compute="_compute_fleetone_tool_assignment_count")

    def _compute_fleetone_tool_assignment_count(self):
        ToolAssignment = self.env["fleetone.tool.assignment"]
        for record in self:
            record.tool_assignment_count = ToolAssignment.search_count([("operational_assignment_id", "=", record.id)])

    def action_open_fleetone_tool_assignments(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Tool Assignments"),
            "res_model": "fleetone.tool.assignment", "view_mode": "list,form,kanban,calendar",
            "domain": [("operational_assignment_id", "=", self.id)],
            "context": {"default_operational_assignment_id": self.id, "default_company_id": self.company_id.id},
        }
