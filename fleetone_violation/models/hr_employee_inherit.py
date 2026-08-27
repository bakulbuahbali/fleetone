# -*- coding: utf-8 -*-
"""HR navigation only; Driver remains the violation identity owner."""

from odoo import fields, models, _


class HrEmployee(models.Model):
    _inherit = "hr.employee"

    fleetone_violation_count = fields.Integer(compute="_compute_fleetone_violation_metrics")
    fleetone_violation_point_balance = fields.Float(compute="_compute_fleetone_violation_metrics")

    def _compute_fleetone_violation_metrics(self):
        for employee in self:
            driver=employee.fleetone_driver_id
            employee.fleetone_violation_count=driver.violation_count if driver else 0
            employee.fleetone_violation_point_balance=driver.violation_point_balance if driver else 0.0

    def action_view_fleetone_violations(self):
        self.ensure_one()
        if not self.fleetone_driver_id:
            return False
        return self.fleetone_driver_id.action_view_fleetone_violations()
