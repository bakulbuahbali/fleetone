
# -*- coding: utf-8 -*-
"""Assignment navigation on the canonical FleetOne Driver Master."""

from odoo import fields, models, _


class FleetOneDriver(models.Model):
    _inherit = "fleetone.driver"

    operational_assignment_count = fields.Integer(
        string="Operational Assignments",
        compute="_compute_operational_assignment_stats",
    )
    active_operational_assignment_count = fields.Integer(
        string="Active Operational Assignments",
        compute="_compute_operational_assignment_stats",
    )

    def _compute_operational_assignment_stats(self):
        Line = self.env["fleetone.assignment.line"]
        for driver in self:
            lines = Line.search([("driver_id", "=", driver.id)])
            driver.operational_assignment_count = len(lines.mapped("assignment_id"))
            driver.active_operational_assignment_count = len(
                lines.filtered(
                    lambda line: line.state == "active"
                    and line.assignment_id.state in ("active", "on_hold")
                ).mapped("assignment_id")
            )

    def action_open_operational_assignments(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Driver Assignments"),
            "res_model": "fleetone.assignment",
            "view_mode": "list,form,kanban,calendar",
            "domain": [("line_ids.driver_id", "=", self.id)],
            "context": {
                "default_company_id": self.company_id.id,
                "default_department_id": self.department_id.id if self.department_id else False,
                "default_location_id": self.home_location_id.id if self.home_location_id else False,
            },
        }

    def action_open_unit_driver_periods(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Unit / Driver Periods"),
            "res_model": "fleetone.driver.assignment",
            "view_mode": "list,form",
            "domain": [("driver_id", "=", self.id)],
        }

