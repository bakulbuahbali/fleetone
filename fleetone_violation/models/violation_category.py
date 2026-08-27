# -*- coding: utf-8 -*-
"""Human-maintained classification for violation codes."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class FleetOneViolationCategory(models.Model):
    _name = "fleetone.violation.category"
    _description = "FleetOne Violation Category"
    _order = "sequence, code, name"

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        index=True,
        help="Leave empty to share the category across companies.",
    )
    active = fields.Boolean(default=True)
    description = fields.Text()
    code_count = fields.Integer(compute="_compute_code_count")

    _uniq_cat_code_company = models.Constraint(
        "UNIQUE(code, company_id)",
        "Violation Category code must be unique inside its company scope.",
    )

    @api.depends("code")
    def _compute_code_count(self):
        Code = self.env["fleetone.violation.code"]
        for record in self:
            record.code_count = Code.search_count([("category_id", "=", record.id)])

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
                if record.code_count:
                    raise UserError(
                        _("Referenced Violation Categories cannot change Code or Company. Archive them instead.")
                    )
        return super().write(vals)

    @api.constrains("code", "company_id")
    def _check_shared_scope_uniqueness(self):
        for record in self:
            if not record.code:
                raise ValidationError(_("Violation Category code is required."))
            scope = [("company_id", "=", record.company_id.id)] if record.company_id else [("company_id", "=", False)]
            if self.search_count([("id", "!=", record.id), ("code", "=", record.code)] + scope):
                raise ValidationError(_("Violation Category code must be unique in its company/shared scope."))

    def unlink(self):
        for record in self:
            if record.code_count:
                raise UserError(_("Referenced Violation Categories cannot be deleted. Archive them instead."))
        return super().unlink()

    def action_view_codes(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Violation Codes"),
            "res_model": "fleetone.violation.code",
            "view_mode": "list,form",
            "domain": [("category_id", "=", self.id)],
            "context": {"default_category_id": self.id, "default_company_id": self.company_id.id if self.company_id else False},
        }
