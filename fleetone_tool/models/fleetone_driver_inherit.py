# -*- coding: utf-8 -*-
"""Driver-level Tool Assignment navigation via the canonical Employee bridge."""
from odoo import fields, models, _


class FleetOneDriver(models.Model):
    _inherit = "fleetone.driver"

    tool_assignment_count = fields.Integer(compute="_compute_fleetone_tool_assignment_count")

    def _compute_fleetone_tool_assignment_count(self):
        Assignment = self.env["fleetone.tool.assignment"]
        for driver in self:
            driver.tool_assignment_count = Assignment.search_count([("driver_id", "=", driver.id)])

    def action_open_fleetone_tool_assignments(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Driver Tool Assignments"),
            "res_model": "fleetone.tool.assignment", "view_mode": "list,form,kanban,calendar",
            "domain": [("driver_id", "=", self.id)],
            "context": {
                "default_driver_id": self.id,
                "default_employee_id": self.employee_id.id if self.employee_id else False,
                "default_company_id": self.company_id.id,
            },
        }
