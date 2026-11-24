# -*- coding: utf-8 -*-
"""Insurance coverage master owned by addon #33."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class FleetOneInsuranceCoverage(models.Model):
    _name = "fleetone.insurance.coverage"
    _description = "FleetOne Insurance Coverage"
    _order = "sequence, code, name"

    name = fields.Char(required=True, translate=True, index="trigram")
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        index=True,
        help="Leave empty to share this coverage definition across companies.",
    )
    active = fields.Boolean(default=True)
    coverage_type = fields.Selection(
        [
            ("comprehensive", "Comprehensive / All Risk"),
            ("total_loss", "Total Loss Only"),
            ("third_party", "Third Party Liability"),
            ("personal_accident", "Personal Accident"),
            ("natural_disaster", "Natural Disaster"),
            ("riot_civil_commotion", "Riot / Civil Commotion"),
            ("theft", "Theft"),
            ("glass", "Glass"),
            ("cargo", "Cargo / Goods"),
            ("other", "Other"),
        ],
        required=True,
        default="comprehensive",
        index=True,
    )
    default_limit = fields.Monetary(currency_field="currency_id")
    default_deductible = fields.Monetary(currency_field="currency_id")
    currency_id = fields.Many2one(
        "res.currency",
        string="Currency",
        default=lambda self: self.env.company.currency_id,
        required=True,
    )
    requires_vehicle = fields.Boolean(default=True)
    requires_driver = fields.Boolean(default=False)
    notes = fields.Text()

    _uniq_coverage_code_company = models.Constraint(
        "UNIQUE(code, company_id)",
        "Insurance Coverage Code must be unique inside its company scope.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            vals["code"] = (vals.get("code") or "").strip().upper()
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        vals = dict(vals)
        if "code" in vals:
            vals["code"] = (vals.get("code") or "").strip().upper()
        if {"code", "company_id"}.intersection(vals):
            for record in self:
                if self.env["fleetone.insurance.policy.coverage"].search_count(
                    [("coverage_id", "=", record.id)]
                ):
                    raise UserError(
                        _("Referenced Coverage definitions cannot change Code or Company. Archive them instead.")
                    )
        return super().write(vals)

    @api.constrains("default_limit", "default_deductible")
    def _check_amounts(self):
        for record in self:
            if record.default_limit < 0 or record.default_deductible < 0:
                raise ValidationError(_("Coverage Limit and Deductible cannot be negative."))

    def unlink(self):
        for record in self:
            if self.env["fleetone.insurance.policy.coverage"].search_count(
                [("coverage_id", "=", record.id)]
            ):
                raise UserError(_("Referenced Coverage definitions cannot be deleted. Archive them instead."))
        return super().unlink()
