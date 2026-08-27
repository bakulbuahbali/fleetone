# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

from ..models.common import require_violation_officer


class FleetOneViolationSettleWizard(models.TransientModel):
    _name = "fleetone.violation.settle.wizard"
    _description = "Record FleetOne Violation Settlement"

    violation_id = fields.Many2one("fleetone.driver.violation", required=True, readonly=True)
    violation_line_id = fields.Many2one("fleetone.driver.violation.line", required=True, domain="[('violation_id', '=', violation_id), ('outstanding_amount', '>', 0)]")
    company_id = fields.Many2one("res.company", related="violation_id.company_id", readonly=True)
    currency_id = fields.Many2one("res.currency", related="violation_id.currency_id", readonly=True)
    settlement_date = fields.Date(required=True, default=fields.Date.context_today)
    method = fields.Selection(
        [("external_payment","External Payment"),("payroll_reference","Payroll Deduction Reference"),("waived","Fine Waiver / Adjustment"),("other","Other External Settlement")],
        default="external_payment", required=True,
    )
    amount = fields.Monetary(currency_field="currency_id", required=True)
    payroll_period_id = fields.Many2one("fleetone.payroll.period", domain="[('company_id', '=', company_id)]")
    reference = fields.Char()
    note = fields.Text()

    @api.onchange("violation_line_id")
    def _onchange_line(self):
        if self.violation_line_id:
            self.amount=self.violation_line_id.outstanding_amount
            if self.violation_line_id.is_payroll_deduct and self.violation_line_id.payroll_deduction_allowed:
                self.method="payroll_reference"

    def action_confirm(self):
        self.ensure_one(); require_violation_officer(self.env)
        if self.violation_line_id.violation_id!=self.violation_id:
            raise ValidationError(_("Settlement Detail must belong to the selected Violation."))
        if self.amount<=0 or self.amount-self.violation_line_id.outstanding_amount>0.00001:
            raise ValidationError(_("Settlement Amount must be greater than zero and cannot exceed the outstanding amount."))
        if self.method=="payroll_reference" and (not self.payroll_period_id or not (self.reference or "").strip()):
            raise ValidationError(_("Payroll reference settlement requires a Payroll Period and external Reference."))
        settlement=self.env["fleetone.violation.settlement"].create({
            "violation_id":self.violation_id.id,
            "violation_line_id":self.violation_line_id.id,
            "company_id":self.company_id.id,
            "settlement_date":self.settlement_date,
            "method":self.method,
            "amount":self.amount,
            "payroll_period_id":self.payroll_period_id.id if self.payroll_period_id else False,
            "reference":self.reference,
            "note":self.note,
        })
        settlement.action_post()
        return {"type":"ir.actions.act_window","name":_("Violation Settlement"),"res_model":"fleetone.violation.settlement","res_id":settlement.id,"view_mode":"form","target":"current"}
