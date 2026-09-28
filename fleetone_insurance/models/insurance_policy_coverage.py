# -*- coding: utf-8 -*-
"""Coverage terms attached to an Insurance Policy."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

from .common import is_internal_insurance_operation, require_insurance_user


class FleetOneInsurancePolicyCoverage(models.Model):
    _name = "fleetone.insurance.policy.coverage"
    _description = "FleetOne Policy Coverage"
    _order = "sequence, id"

    policy_id = fields.Many2one(
        "fleetone.insurance.policy", required=True, ondelete="cascade", index=True
    )
    company_id = fields.Many2one(
        "res.company", related="policy_id.company_id", store=True, readonly=True, index=True
    )
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    coverage_id = fields.Many2one(
        "fleetone.insurance.coverage", required=True, ondelete="restrict", index=True
    )
    currency_id = fields.Many2one(
        "res.currency", related="policy_id.currency_id", store=True, readonly=True
    )
    coverage_limit = fields.Monetary(currency_field="currency_id")
    deductible = fields.Monetary(currency_field="currency_id")
    rate_percent = fields.Float(
        string="Rate %",
        digits=(16, 6),
        help="Optional premium rate reference for this coverage. It does not post accounting.",
    )
    effective_date = fields.Date()
    expiry_date = fields.Date()
    terms = fields.Text()

    _uniq_policy_coverage = models.Constraint(
        "UNIQUE(policy_id, coverage_id)",
        "The same Coverage may only appear once on a Policy.",
    )

    @api.onchange("coverage_id")
    def _onchange_coverage_id(self):
        for line in self:
            if not line.coverage_id:
                continue
            line.coverage_limit = line.coverage_limit or line.coverage_id.default_limit
            line.deductible = line.deductible or line.coverage_id.default_deductible

    @api.constrains("coverage_limit", "deductible", "rate_percent")
    def _check_amounts(self):
        for line in self:
            if line.coverage_limit < 0 or line.deductible < 0 or line.rate_percent < 0:
                raise ValidationError(_("Coverage Limit, Deductible, and Rate cannot be negative."))

    @api.constrains("effective_date", "expiry_date")
    def _check_dates(self):
        for line in self:
            if line.effective_date and line.expiry_date and line.expiry_date < line.effective_date:
                raise ValidationError(_("Coverage Expiry Date cannot precede Effective Date."))

    @api.model_create_multi
    def create(self, vals_list):
        require_insurance_user(self.env)
        if not is_internal_insurance_operation(self.env):
            for vals in vals_list:
                policy = self.env["fleetone.insurance.policy"].browse(vals.get("policy_id"))
                if policy and policy.state != "draft":
                    raise AccessError(_("Add Coverage to an active Policy through a controlled Endorsement."))
        return super().create(vals_list)

    def write(self, vals):
        if not is_internal_insurance_operation(self.env):
            require_insurance_user(self.env)
            if any(line.policy_id.state != "draft" for line in self):
                raise AccessError(_("Modify active Coverage Terms through a controlled Endorsement."))
        return super().write(vals)

    def unlink(self):
        require_insurance_user(self.env)
        for line in self:
            if line.policy_id.state not in ("draft",):
                raise AccessError(_("Coverage rows can only be removed while the Policy is Draft. Use an Endorsement afterward."))
        return super().unlink()

