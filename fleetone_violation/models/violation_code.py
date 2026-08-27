# -*- coding: utf-8 -*-
"""FleetWise-style Violation Code master with enterprise defaults."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class FleetOneViolationCode(models.Model):
    _name = "fleetone.violation.code"
    _description = "FleetOne Violation Code"
    _order = "sequence, code, name"
    _rec_name = "code"

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        index=True,
        help="Leave empty to share this code across companies.",
    )
    active = fields.Boolean(default=True)
    category_id = fields.Many2one(
        "fleetone.violation.category",
        required=True,
        ondelete="restrict",
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    severity = fields.Selection(
        [("minor", "Minor"), ("moderate", "Moderate"), ("major", "Major"), ("critical", "Critical")],
        default="moderate",
        required=True,
        index=True,
    )
    currency_id = fields.Many2one(
        "res.currency",
        required=True,
        default=lambda self: self.env.company.currency_id,
        help="Currency for the default fine. Shared codes should normally keep Default Fine at zero.",
    )
    default_points = fields.Float(default=0.0)
    default_fine = fields.Monetary(currency_field="currency_id", default=0.0)
    default_due_days = fields.Integer(default=30)
    appeal_allowed = fields.Boolean(default=True)
    appeal_days = fields.Integer(default=14)
    payroll_deduction_allowed = fields.Boolean(
        default=False,
        help="Allows an operational payroll-deduction reference. This addon never posts payroll or accounting entries.",
    )
    requires_manager_review = fields.Boolean(default=False)
    requires_court = fields.Boolean(default=False)
    description = fields.Text()
    violation_line_count = fields.Integer(compute="_compute_usage")

    _uniq_violation_code_company = models.Constraint(
        "UNIQUE(code, company_id)",
        "Violation Code must be unique inside its company scope.",
    )

    @api.depends("code")
    def _compute_usage(self):
        Line = self.env["fleetone.driver.violation.line"]
        for record in self:
            record.violation_line_count = Line.search_count([("violation_code_id", "=", record.id)])


    @api.onchange("company_id")
    def _onchange_company_currency(self):
        for record in self:
            if record.company_id:
                record.currency_id = record.company_id.currency_id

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
                if record.violation_line_count:
                    raise UserError(_("Used Violation Codes cannot change Code or Company. Archive them instead."))
        return super().write(vals)

    @api.constrains("code", "company_id")
    def _check_shared_scope_uniqueness(self):
        for record in self:
            if not record.code:
                raise ValidationError(_("Violation Code is required."))
            scope = [("company_id", "=", record.company_id.id)] if record.company_id else [("company_id", "=", False)]
            if self.search_count([("id", "!=", record.id), ("code", "=", record.code)] + scope):
                raise ValidationError(_("Violation Code must be unique in its company/shared scope."))

    @api.constrains("default_points", "default_fine", "default_due_days", "appeal_days")
    def _check_nonnegative_values(self):
        for record in self:
            if record.default_points < 0 or record.default_fine < 0:
                raise ValidationError(_("Default Points and Default Fine cannot be negative."))
            if not record.company_id and record.default_fine:
                raise ValidationError(_("A shared Violation Code must keep Default Fine at zero because fine currency is company-specific."))
            if record.company_id and record.currency_id != record.company_id.currency_id:
                raise ValidationError(_("Violation Code currency must match its Company currency."))
            if record.default_due_days < 0 or record.appeal_days < 0:
                raise ValidationError(_("Due Days and Appeal Days cannot be negative."))

    @api.constrains("category_id", "company_id")
    def _check_category_company(self):
        for record in self:
            if record.category_id.company_id and record.category_id.company_id != record.company_id:
                raise ValidationError(_("Violation Category must be shared or belong to the Violation Code company."))

    def unlink(self):
        for record in self:
            if record.violation_line_count:
                raise UserError(_("Used Violation Codes cannot be deleted. Archive them instead."))
        return super().unlink()

    def action_view_violations(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Violations Using This Code"),
            "res_model": "fleetone.driver.violation",
            "view_mode": "list,form,kanban,calendar",
            "domain": [("line_ids.violation_code_id", "=", self.id)],
        }
