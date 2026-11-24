
# -*- coding: utf-8 -*-
"""Read-only Assignment navigation for HR Employee."""

from odoo import fields, models, _


class HREmployee(models.Model):
    _inherit = "hr.employee"

    fleetone_assignment_count = fields.Integer(
        string="FleetOne Assignments",
        compute="_compute_fleetone_assignment_count",
    )

    def _compute_fleetone_assignment_count(self):
        Assignment = self.env["fleetone.assignment"]
        for employee in self:
            employee.fleetone_assignment_count = Assignment.search_count(
                [("line_ids.employee_id", "=", employee.id)]
            )

    def action_open_fleetone_assignments(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Assignments"),
            "res_model": "fleetone.assignment",
            "view_mode": "list,form,kanban,calendar",
            "domain": [("line_ids.employee_id", "=", self.id)],
            "context": {"default_company_id": self.company_id.id},
        }

