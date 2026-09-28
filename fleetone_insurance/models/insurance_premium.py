# -*- coding: utf-8 -*-
"""Premium and installment schedule lines; accounting posting stays outside #33."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

from .common import internal_context, is_internal_insurance_operation, require_insurance_user


class FleetOneInsurancePremium(models.Model):
    _name = "fleetone.insurance.premium"
    _description = "FleetOne Insurance Premium"
    _order = "due_date, sequence, id"

    policy_id = fields.Many2one(
        "fleetone.insurance.policy", required=True, ondelete="cascade", index=True
    )
    company_id = fields.Many2one(
        "res.company", related="policy_id.company_id", store=True, readonly=True, index=True
    )
    sequence = fields.Integer(default=10)
    premium_type = fields.Selection(
        [
            ("base", "Base Premium"),
            ("coverage", "Additional Coverage"),
            ("tax", "Tax / Levy"),
            ("stamp", "Stamp / Administration"),
            ("discount", "Discount"),
            ("installment", "Installment"),
            ("other", "Other"),
        ],
        required=True,
        default="base",
        index=True,
    )
    description = fields.Char(required=True)
    currency_id = fields.Many2one(
        "res.currency", related="policy_id.currency_id", store=True, readonly=True
    )
    amount = fields.Monetary(currency_field="currency_id", required=True)
    due_date = fields.Date(index=True)
    payment_reference = fields.Char()
    paid_date = fields.Date(readonly=True, copy=False)
    paid = fields.Boolean(readonly=True, copy=False, index=True)
    note = fields.Text()

    @api.constrains("amount")
    def _check_amount(self):
        for line in self:
            if line.premium_type != "discount" and line.amount < 0:
                raise ValidationError(_("Premium Amount cannot be negative except for Discount rows."))
            if line.premium_type == "discount" and line.amount > 0:
                raise ValidationError(_("Discount rows must use zero or a negative Amount."))

    @api.model_create_multi
    def create(self, vals_list):
        require_insurance_user(self.env)
        return super().create(vals_list)

    def write(self, vals):
        if not is_internal_insurance_operation(self.env):
            require_insurance_user(self.env)
            if {"paid", "paid_date"}.intersection(vals):
                raise AccessError(_("Use Mark Paid / Reset Payment Evidence actions."))
        return super().write(vals)

    def unlink(self):
        require_insurance_user(self.env)
        for line in self:
            if line.policy_id.state != "draft" or line.paid:
                raise AccessError(_("Only unpaid Premium rows on Draft Policies may be deleted."))
        return super().unlink()

    def action_mark_paid(self):
        require_insurance_user(self.env)
        today = fields.Date.context_today(self)
        self.with_context(**internal_context()).write({"paid": True, "paid_date": today})
        return True

    def action_reset_payment(self):
        require_insurance_user(self.env)
        self.with_context(**internal_context()).write({"paid": False, "paid_date": False})
        return True

