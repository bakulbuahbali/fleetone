# -*- coding: utf-8 -*-
"""Controlled reason codes for FleetWise-style non-repair employee time."""
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

from .common import has_internal_token, require_payroll_manager


class FleetOnePayrollReason(models.Model):
    _name = "fleetone.payroll.reason"
    _description = "FleetOne Payroll / Time Reason"
    _order = "sequence, code, id"

    active = fields.Boolean(default=True, index=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one("res.company", index=True, ondelete="cascade")
    code = fields.Char(required=True, index=True)
    name = fields.Char(required=True)
    time_type = fields.Selection(
        [
            ("training", "Training"),
            ("vacation", "Vacation / Leave"),
            ("sick", "Sick Time"),
            ("admin", "Administrative"),
            ("other", "Other"),
        ],
        required=True,
        default="other",
        index=True,
    )
    paid = fields.Boolean(default=True, help="Informational payroll classification only; this addon does not post payslips.")
    description = fields.Text()

    _reason_code_company_uniq = models.Constraint(
        "UNIQUE(company_id, code)",
        "Payroll / Time Reason code must be unique per company.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        if not has_internal_token(self.env):
            require_payroll_manager(self.env)
        for vals in vals_list:
            if vals.get("code"):
                vals["code"] = vals["code"].strip().upper()
        return super().create(vals_list)

    def write(self, vals):
        if not has_internal_token(self.env):
            require_payroll_manager(self.env)
        vals = dict(vals)
        if vals.get("code"):
            vals["code"] = vals["code"].strip().upper()
        return super().write(vals)

    def unlink(self):
        require_payroll_manager(self.env)
        if self.env["fleetone.driver.time"].search_count([("reason_id", "in", self.ids)]):
            raise ValidationError(_("Reason codes already used by Time Tracker records must be archived, not deleted."))
        return super().unlink()

