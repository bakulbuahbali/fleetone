# -*- coding: utf-8 -*-
"""Operational claim cost/evidence rows; no accounting posting is owned here."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

from .common import (
    is_internal_insurance_operation,
    require_insurance_adjuster,
    require_insurance_user,
    require_insurance_viewer,
)


class FleetOneInsuranceClaimCost(models.Model):
    _name = "fleetone.insurance.claim.cost"
    _description = "FleetOne Insurance Claim Cost"
    _order = "cost_date, sequence, id"

    claim_id = fields.Many2one(
        "fleetone.insurance.claim", required=True, ondelete="cascade", index=True
    )
    company_id = fields.Many2one(
        "res.company", related="claim_id.company_id", store=True, readonly=True, index=True
    )
    sequence = fields.Integer(default=10)
    cost_type = fields.Selection(
        [
            ("repair", "Repair"),
            ("parts", "Parts"),
            ("labor", "Labor"),
            ("towing", "Towing"),
            ("survey", "Survey / Adjuster"),
            ("medical", "Medical / Personal Accident"),
            ("third_party", "Third Party"),
            ("deductible", "Deductible"),
            ("other", "Other"),
        ],
        required=True,
        default="repair",
        index=True,
    )
    description = fields.Char(required=True)
    vendor_id = fields.Many2one("res.partner", ondelete="restrict", index=True)
    cost_date = fields.Date(required=True, default=fields.Date.context_today, index=True)
    currency_id = fields.Many2one(
        "res.currency", related="claim_id.currency_id", store=True, readonly=True
    )
    claimed_amount = fields.Monetary(currency_field="currency_id", required=True)
    approved_amount = fields.Monetary(currency_field="currency_id")
    paid_amount = fields.Monetary(currency_field="currency_id")
    external_reference = fields.Char()
    note = fields.Text()

    @api.constrains("claimed_amount", "approved_amount", "paid_amount")
    def _check_amounts(self):
        for row in self:
            if min(row.claimed_amount, row.approved_amount, row.paid_amount) < 0:
                raise ValidationError(_("Claim Cost amounts cannot be negative."))
            if row.approved_amount > row.claimed_amount:
                raise ValidationError(_("Approved Amount cannot exceed Claimed Amount on a cost row."))
            if row.paid_amount > row.approved_amount:
                raise ValidationError(_("Paid Amount cannot exceed Approved Amount on a cost row."))

    @api.model_create_multi
    def create(self, vals_list):
        require_insurance_user(self.env)
        return super().create(vals_list)

    def write(self, vals):
        if not is_internal_insurance_operation(self.env):
            if any(row.claim_id.state in ("rejected", "closed", "paid") for row in self):
                raise AccessError(_("Claim Costs on Paid/Rejected/Closed Claims are locked."))
            if any(row.claim_id.state in ("survey", "approved") for row in self):
                require_insurance_adjuster(self.env)
            else:
                require_insurance_user(self.env)
        return super().write(vals)

    def unlink(self):
        require_insurance_adjuster(self.env)
        for row in self:
            if row.claim_id.state not in ("draft", "submitted", "survey"):
                raise AccessError(_("Claim Costs cannot be deleted after approval/rejection."))
        return super().unlink()


    def action_open_vendor(self):
        """Open the vendor/repairer behind this cost row without changing claim state."""
        self.ensure_one()
        require_insurance_viewer(self.env)
        if not self.vendor_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Claim Cost Vendor"),
            "res_model": "res.partner",
            "res_id": self.vendor_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_claim(self):
        """Navigation helper used by standalone Claim Cost views."""
        self.ensure_one()
        require_insurance_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Insurance Claim"),
            "res_model": "fleetone.insurance.claim",
            "res_id": self.claim_id.id,
            "view_mode": "form",
            "target": "current",
        }

