
# -*- coding: utf-8 -*-
"""Assignment Type master."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class FleetOneAssignmentType(models.Model):
    _name = "fleetone.assignment.type"
    _description = "FleetOne Assignment Type"
    _order = "sequence, code, name"

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        index=True,
        help="Leave empty to share this Assignment Type across companies.",
    )
    active = fields.Boolean(default=True)
    assignment_scope = fields.Selection(
        [
            ("operational", "Operational"),
            ("project", "Project"),
            ("temporary", "Temporary"),
            ("contract", "Contract"),
            ("shuttle", "Shuttle"),
            ("other", "Other"),
        ],
        default="operational",
        required=True,
    )
    default_sla_hours = fields.Float(
        string="Default SLA Hours",
        default=24.0,
        help="Default maximum planned duration copied to new assignments.",
    )
    require_vehicle = fields.Boolean(default=True)
    require_driver = fields.Boolean(default=True)
    allow_multiple_units = fields.Boolean(default=True)
    description = fields.Text()

    _uniq_type_code_company = models.Constraint(
        "UNIQUE(code, company_id)",
        "Assignment Type code must be unique inside its company scope.",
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
                if self.env["fleetone.assignment"].search_count([("assignment_type_id", "=", record.id)]):
                    raise UserError(
                        _("Referenced Assignment Types cannot change Code or Company. Archive them instead.")
                    )
        return super().write(vals)

    @api.constrains("code", "company_id")
    def _check_code_scope(self):
        for record in self:
            scope = [("company_id", "=", record.company_id.id)] if record.company_id else [("company_id", "=", False)]
            if self.search_count([("id", "!=", record.id), ("code", "=", record.code)] + scope):
                raise ValidationError(_("Assignment Type code must be unique inside its company/shared scope."))

    @api.constrains("default_sla_hours")
    def _check_sla(self):
        for record in self:
            if record.default_sla_hours < 0:
                raise ValidationError(_("Default SLA Hours cannot be negative."))

    def unlink(self):
        for record in self:
            if self.env["fleetone.assignment"].search_count([("assignment_type_id", "=", record.id)]):
                raise UserError(_("Referenced Assignment Types cannot be deleted. Archive them instead."))
        return super().unlink()

