
# -*- coding: utf-8 -*-
"""Human-readable Contract Type master."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class FleetOneContractType(models.Model):
    _name = "fleetone.contract.type"
    _description = "FleetOne Contract Type"
    _order = "sequence, code, name"

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        index=True,
        help="Leave empty to share this Contract Type across companies.",
    )
    active = fields.Boolean(default=True)
    contract_scope = fields.Selection(
        [
            ("operational", "Operational Service"),
            ("rental", "Rental"),
            ("lease", "Lease"),
            ("maintenance", "Maintenance / Service"),
            ("fuel", "Fuel"),
            ("warranty", "Warranty"),
            ("postal", "Postal / Mail"),
            ("project", "Project"),
            ("other", "Other"),
        ],
        default="operational",
        required=True,
    )
    default_notice_days = fields.Integer(default=30)
    default_sla_response_hours = fields.Float(default=0.0)
    default_sla_resolution_hours = fields.Float(default=0.0)
    require_unit_coverage = fields.Boolean(default=False)
    description = fields.Text()

    _uniq_contract_type_code_company = models.Constraint(
        "UNIQUE(code, company_id)",
        "Contract Type code must be unique inside its company scope.",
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
                if self.env["fleetone.contract"].search_count([("contract_type_id", "=", record.id)]):
                    raise UserError(_("Referenced Contract Types cannot change Code or Company. Archive them instead."))
        return super().write(vals)

    @api.constrains("code", "company_id")
    def _check_code_scope(self):
        for record in self:
            scope = [("company_id", "=", record.company_id.id)] if record.company_id else [("company_id", "=", False)]
            if self.search_count([("id", "!=", record.id), ("code", "=", record.code)] + scope):
                raise ValidationError(_("Contract Type code must be unique inside its company/shared scope."))

    @api.constrains(
        "default_notice_days",
        "default_sla_response_hours",
        "default_sla_resolution_hours",
    )
    def _check_nonnegative_defaults(self):
        for record in self:
            if record.default_notice_days < 0:
                raise ValidationError(_("Default Notice Days cannot be negative."))
            if record.default_sla_response_hours < 0 or record.default_sla_resolution_hours < 0:
                raise ValidationError(_("Default SLA hours cannot be negative."))

    def unlink(self):
        for record in self:
            if self.env["fleetone.contract"].search_count([("contract_type_id", "=", record.id)]):
                raise UserError(_("Referenced Contract Types cannot be deleted. Archive them instead."))
        return super().unlink()

