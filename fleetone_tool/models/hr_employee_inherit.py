# -*- coding: utf-8 -*-
"""Employee custody navigation. #30's Tracker-era dynamic fields remain authoritative."""
from odoo import fields, models, _


class HrEmployee(models.Model):
    _inherit = "hr.employee"

    fleetone_tool_overdue_count = fields.Integer(compute="_compute_fleetone_tool_overdue_count")

    def _compute_fleetone_tool_overdue_count(self):
        Assignment = self.env["fleetone.tool.assignment"]
        for employee in self:
            employee.fleetone_tool_overdue_count = Assignment.search_count([
                ("employee_id", "=", employee.id), ("state", "=", "issued"), ("is_overdue", "=", True),
            ])

    def action_open_fleetone_tool_overdue(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Overdue Tool Custody"),
            "res_model": "fleetone.tool.assignment", "view_mode": "list,form,kanban,calendar",
            "domain": [("employee_id", "=", self.id), ("state", "=", "issued"), ("is_overdue", "=", True)],
        }

    def action_open_fleetone_tool_quick_issue(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Quick Issue Tools"),
            "res_model": "fleetone.tool.quick.issue.wizard", "view_mode": "form", "target": "new",
            "context": {"default_employee_id": self.id, "default_company_id": self.company_id.id if self.company_id else self.env.company.id},
        }
