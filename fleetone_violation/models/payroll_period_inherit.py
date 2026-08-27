# -*- coding: utf-8 -*-
"""Operational references from settlements to Payroll Time #28; never payroll posting."""

from odoo import fields, models, _


class FleetOnePayrollPeriod(models.Model):
    _inherit = "fleetone.payroll.period"

    violation_settlement_count = fields.Integer(compute="_compute_violation_settlement_count")
    violation_settlement_reference_amount = fields.Monetary(
        currency_field="currency_id", compute="_compute_violation_settlement_count",
        help="Posted Violation settlements referencing this period. Evidence only; not a payroll-posted amount.",
    )

    def _compute_violation_settlement_count(self):
        Settlement=self.env["fleetone.violation.settlement"]
        for period in self:
            rows=Settlement.search([("payroll_period_id","=",period.id),("state","=","posted")])
            period.violation_settlement_count=len(rows)
            period.violation_settlement_reference_amount=sum(rows.mapped("amount"))

    def action_view_violation_settlement_references(self):
        self.ensure_one()
        return {"type":"ir.actions.act_window","name":_("Violation Settlement References"),"res_model":"fleetone.violation.settlement","view_mode":"list,form","domain":[("payroll_period_id","=",self.id)]}
