# -*- coding: utf-8 -*-
"""Compliance summary and navigation on the canonical HR Employee.

Employee compliance is intentionally a downstream governance view. Driver
licensing remains owned by ``fleetone_license_cert`` and Employee identity
remains owned by Odoo HR.
"""

from odoo import fields, models, _

from .common import require_compliance_officer, require_compliance_viewer


class HrEmployee(models.Model):
    _inherit = "hr.employee"

    fleetone_compliance_task_count = fields.Integer(
        string="Compliance Tasks",
        compute="_compute_fleetone_compliance_summary",
    )
    fleetone_compliance_open_task_count = fields.Integer(
        string="Open Compliance Tasks",
        compute="_compute_fleetone_compliance_summary",
    )
    fleetone_compliance_issue_count = fields.Integer(
        string="Open Compliance Findings",
        compute="_compute_fleetone_compliance_summary",
    )
    fleetone_compliance_score = fields.Float(
        string="Compliance Score",
        compute="_compute_fleetone_compliance_summary",
    )
    fleetone_compliance_state = fields.Selection(
        selection=[
            ("not_configured", "Not Configured"),
            ("compliant", "Compliant"),
            ("warning", "Attention"),
            ("non_compliant", "Non-Compliant"),
        ],
        string="Compliance Status",
        compute="_compute_fleetone_compliance_summary",
    )

    def _compute_fleetone_compliance_summary(self):
        Task = self.env["fleetone.compliance.task"]
        Finding = self.env["fleetone.compliance.violation"]

        for employee in self:
            tasks = Task.search(
                [
                    ("employee_id", "=", employee.id),
                    ("active", "=", True),
                ]
            )
            open_tasks = tasks.filtered(lambda task: task.state != "closed")
            issues = Finding.search_count(
                [
                    ("employee_id", "=", employee.id),
                    ("state", "not in", ("closed", "waived")),
                ]
            )
            scored_tasks = tasks.filtered(
                lambda task: task.evaluation_result not in ("unknown", False)
            )
            if scored_tasks:
                score = sum(scored_tasks.mapped("score")) / len(scored_tasks)
            elif tasks and all(
                task.state in ("compliant", "waived", "closed") for task in tasks
            ):
                score = 100.0
            else:
                score = 0.0

            if not tasks:
                state = "not_configured"
            elif issues or any(
                task.state == "non_compliant"
                or (
                    task.evaluation_result == "fail"
                    and task.requirement_id.blocking
                )
                for task in open_tasks
            ):
                state = "non_compliant"
            elif any(
                task.attention_state in ("due_soon", "overdue")
                or task.evaluation_result == "warning"
                for task in open_tasks
            ):
                state = "warning"
            else:
                state = "compliant"

            employee.fleetone_compliance_task_count = len(tasks)
            employee.fleetone_compliance_open_task_count = len(open_tasks)
            employee.fleetone_compliance_issue_count = issues
            employee.fleetone_compliance_score = score
            employee.fleetone_compliance_state = state

    def action_open_fleetone_compliance_tasks(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Employee Compliance Tasks"),
            "res_model": "fleetone.compliance.task",
            "view_mode": "list,kanban,form,calendar,pivot,graph",
            "domain": [("employee_id", "=", self.id)],
            "context": {
                "default_company_id": self.company_id.id,
                "default_target_scope": "employee",
                "default_employee_id": self.id,
            },
        }

    def action_open_fleetone_compliance_findings(self):
        self.ensure_one()
        require_compliance_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Employee Compliance Findings"),
            "res_model": "fleetone.compliance.violation",
            "view_mode": "list,kanban,form,calendar,pivot,graph",
            "domain": [("employee_id", "=", self.id)],
            "context": {
                "default_company_id": self.company_id.id,
                "default_employee_id": self.id,
            },
        }

    def action_assign_fleetone_compliance_requirements(self):
        self.ensure_one()
        require_compliance_officer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Assign Compliance Requirements"),
            "res_model": "fleetone.compliance.assign.requirements.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_company_id": self.company_id.id,
                "default_target_scope": "employee",
                "default_employee_id": self.id,
            },
        }

