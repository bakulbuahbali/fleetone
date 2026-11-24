



# -*- coding: utf-8 -*-
"""Reusable pre/post-trip inspection templates."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class FleetOneTripInspectionTemplate(models.Model):
    _name = "fleetone.trip.inspection.template"
    _description = "FleetOne Trip Inspection Template"
    _order = "code, name, id"

    name = fields.Char(required=True)
    code = fields.Char(required=True, index=True)
    company_id = fields.Many2one("res.company", index=True, help="Leave empty to share this template across companies.")
    inspection_type = fields.Selection(
        [("pretrip", "Pre-Trip"), ("posttrip", "Post-Trip"), ("both", "Pre & Post Trip")],
        default="pretrip",
        required=True,
        index=True,
    )
    active = fields.Boolean(default=True)
    line_ids = fields.One2many("fleetone.trip.inspection.template.line", "template_id", copy=True)
    notes = fields.Text()
    inspection_count = fields.Integer(compute="_compute_inspection_count")

    _uniq_trip_inspection_template_code_company = models.Constraint(
        "UNIQUE(code, company_id)",
        "Inspection Template code must be unique inside its company scope.",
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
            for template in self:
                if self.env["fleetone.trip.inspection"].search_count([("template_id", "=", template.id)]):
                    raise UserError(_("Referenced Inspection Templates cannot change Code or Company. Archive them instead."))
        return super().write(vals)

    @api.constrains("code", "company_id")
    def _check_code_scope(self):
        for template in self:
            scope = [("company_id", "=", template.company_id.id)] if template.company_id else [("company_id", "=", False)]
            if self.search_count([("id", "!=", template.id), ("code", "=", template.code)] + scope):
                raise ValidationError(_("Inspection Template code must be unique inside its company/shared scope."))

    def _compute_inspection_count(self):
        Inspection = self.env["fleetone.trip.inspection"]
        for template in self:
            template.inspection_count = Inspection.search_count([("template_id", "=", template.id)])

    def action_open_inspections(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Inspections"), "res_model": "fleetone.trip.inspection", "view_mode": "list,form", "domain": [("template_id", "=", self.id)]}




