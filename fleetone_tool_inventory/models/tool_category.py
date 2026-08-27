# -*- coding: utf-8 -*-
"""Human-maintainable Tool Category configuration."""
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class FleetOneToolCategory(models.Model):
    _name = "fleetone.tool.category"
    _description = "FleetOne Tool Category"
    _order = "sequence, code, name"

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one(
        "res.company", string="Company", index=True,
        help="Leave empty to share this Tool Category across companies.",
    )
    active = fields.Boolean(default=True)
    requires_serial = fields.Boolean(default=True)
    requires_inspection = fields.Boolean(default=True)
    inspection_interval_days = fields.Integer(default=90)
    requires_calibration = fields.Boolean(default=False)
    calibration_interval_days = fields.Integer(default=365)
    default_criticality = fields.Selection(
        [("low", "Low"), ("normal", "Normal"), ("high", "High"), ("critical", "Critical")],
        default="normal", required=True,
    )
    notes = fields.Text()

    _uniq_cat_code = models.Constraint(
        "UNIQUE(code, company_id)",
        "Tool Category code must be unique inside its company scope.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        prepared=[]
        for incoming in vals_list:
            vals=dict(incoming)
            vals["code"]=(vals.get("code") or "").strip().upper()
            prepared.append(vals)
        return super().create(prepared)

    def write(self, vals):
        vals=dict(vals)
        if "code" in vals:
            vals["code"]=(vals.get("code") or "").strip().upper()
        if {"code", "company_id"}.intersection(vals):
            for record in self:
                if self.env["fleetone.tool.inventory"].search_count([("category_id", "=", record.id)]):
                    raise UserError(_("Referenced Tool Categories cannot change Code or Company. Archive them instead."))
        return super().write(vals)

    @api.constrains("code", "company_id")
    def _check_code_scope(self):
        for record in self:
            scope = [("company_id", "=", record.company_id.id)] if record.company_id else [("company_id", "=", False)]
            if self.search_count([("id", "!=", record.id), ("code", "=", record.code)] + scope):
                raise ValidationError(_("Tool Category code must be unique inside its company/shared scope."))

    @api.constrains("inspection_interval_days", "calibration_interval_days")
    def _check_intervals(self):
        for record in self:
            if record.inspection_interval_days < 0 or record.calibration_interval_days < 0:
                raise ValidationError(_("Inspection and Calibration intervals cannot be negative."))

    def unlink(self):
        for record in self:
            if self.env["fleetone.tool.inventory"].search_count([("category_id", "=", record.id)]):
                raise UserError(_("Referenced Tool Categories cannot be deleted. Archive them instead."))
        return super().unlink()
