# -*- coding: utf-8 -*-
"""Flexible reporting dimensions retained from the original FleetOne Cost addon."""

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneCostDimension(models.Model):
    _name = "fleetone.cost.dimension"
    _description = "FleetOne Cost Dimension"
    _order = "dimension_type, sequence, code, id"
    _rec_name = "display_name"

    active = fields.Boolean(default=True, index=True)
    dimension_type = fields.Selection(
        [
            ("department", "Department"),
            ("location", "Location"),
            ("cost_center", "Cost Center"),
            ("project", "Project"),
            ("other", "Other"),
        ],
        required=True, default="department", index=True,
    )
    sequence = fields.Integer(default=10, index=True)
    code = fields.Char(required=True, index=True)
    name = fields.Char(required=True, index=True)
    display_name = fields.Char(compute="_compute_display_name", store=True, index=True)
    company_id = fields.Many2one(
        "res.company", default=lambda self: self.env.company, index=True
    )
    note = fields.Text(string="Notes")
    color = fields.Integer(string="Color Index", default=0)

    _dimension_company_code_unique = models.Constraint(
        "UNIQUE (company_id, dimension_type, code)",
        "Cost Dimension Code must be unique for the same company and type.",
    )

    @api.depends("dimension_type", "code", "name")
    def _compute_display_name(self):
        labels = dict(self._fields["dimension_type"].selection)
        for record in self:
            type_label = labels.get(record.dimension_type, record.dimension_type or "")
            record.display_name = f"[{type_label}:{record.code}] {record.name}"

    @api.onchange("code")
    def _onchange_code_normalize(self):
        for record in self:
            record.code = (record.code or "").strip().upper().replace(" ", "_")

    @api.constrains("code")
    def _check_code_not_empty(self):
        for record in self:
            if not (record.code or "").strip():
                raise ValidationError(_("Cost Dimension Code cannot be empty."))

    @api.constrains("company_id", "dimension_type", "code")
    def _check_dimension_uniqueness_with_shared_scope(self):
        # SQL UNIQUE does not collapse NULL company values; this is the shared-record backstop.
        for record in self:
            domain = [
                ("id", "!=", record.id),
                ("dimension_type", "=", record.dimension_type),
                ("code", "=", record.code),
                ("company_id", "=", record.company_id.id if record.company_id else False),
            ]
            if self.with_context(active_test=False).search_count(domain):
                raise ValidationError(
                    _("Cost Dimension Code must be unique for the same company and type.")
                )

    def name_get(self):
        return [(record.id, record.display_name) for record in self]

    @api.model
    @api.readonly
    def _name_search(self, name="", domain=None, operator="ilike", limit=100, order=None):
        domain = list(domain or [])
        if name:
            domain = ["|", ("code", operator, name), ("name", operator, name)] + domain
        return self._search(domain, limit=limit, order=order)

    @api.model
    def get_or_create(self, dimension_type, code, name, company_id=None):
        code = (code or "").strip().upper().replace(" ", "_")
        if not code:
            raise ValidationError(_("Cost Dimension Code is required."))
        company_id = company_id or self.env.company.id
        record = self.search([
            ("dimension_type", "=", dimension_type),
            ("code", "=", code),
            ("company_id", "=", company_id),
        ], limit=1)
        return record or self.create({
            "dimension_type": dimension_type,
            "code": code,
            "name": name or code,
            "company_id": company_id,
        })

