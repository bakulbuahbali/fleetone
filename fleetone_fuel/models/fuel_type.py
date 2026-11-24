


# -*- coding: utf-8 -*-
"""Fuel Type policy master for conventional FleetOne fuel/BBM."""

import re

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

_CODE_RE = re.compile(r"^[A-Z0-9][A-Z0-9_-]{0,31}$")


class FleetOneFuelType(models.Model):
    _name = "fleetone.fuel.type"
    _description = "FleetOne Fuel Type"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, code, id"

    name = fields.Char(required=True, translate=True, tracking=True, index="trigram")
    code = fields.Char(required=True, tracking=True, index=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True, tracking=True)
    company_id = fields.Many2one(
        "res.company", string="Company", index=True, default=lambda self: self.env.company,
        ondelete="cascade", help="Leave empty for a shared Fuel Type."
    )
    fuel_class = fields.Selection([
        ("diesel", "Diesel / Solar"),
        ("gasoline", "Gasoline / Petrol"),
        ("biodiesel", "Biodiesel Blend"),
        ("cng", "CNG"),
        ("lng", "LNG"),
        ("lpg", "LPG"),
        ("other", "Other Conventional Fuel"),
    ], required=True, default="diesel", tracking=True, index=True)
    uom_id = fields.Many2one("uom.uom", string="Default UoM", required=True, ondelete="restrict", tracking=True)
    part_id = fields.Many2one(
        "fleetone.part", string="Fuel Inventory Part", ondelete="restrict", tracking=True,
        domain="[('state', '=', 'active'), ('company_id', '=', company_id)]",
        help="Stockable FleetOne Part used by tank receipts and tank issues."
    )
    cost_code_id = fields.Many2one(
        "fleetone.cost.code", string="Default Cost Code", ondelete="restrict", tracking=True,
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]"
    )
    efficiency_mode = fields.Selection([
        ("auto", "Auto from Primary Meter"),
        ("mpg", "Distance / Volume (MPG-style)"),
        ("gph", "Volume / Hour (GPH-style)"),
        ("none", "No Efficiency Calculation"),
    ], required=True, default="auto", tracking=True)
    mpg_min = fields.Float(digits=(16, 4), help="Optional Fuel Type minimum. Zero uses company/Base policy.")
    mpg_max = fields.Float(digits=(16, 4), help="Optional Fuel Type maximum. Zero uses company/Base policy.")
    gph_min = fields.Float(digits=(16, 4), help="Optional Fuel Type minimum. Zero uses company/Base policy.")
    gph_max = fields.Float(digits=(16, 4), help="Optional Fuel Type maximum. Zero uses company/Base policy.")
    max_quantity_per_ticket = fields.Float(digits="Product Unit", help="Zero disables this Fuel Type outlier rule.")
    require_meter = fields.Boolean(default=True, tracking=True)
    allow_external_purchase = fields.Boolean(default=True, tracking=True)
    notes = fields.Text()

    _code_company_unique = models.Constraint(
        "UNIQUE(code, company_id)", "Fuel Type Code must be unique within its company/shared scope."
    )
    _quantity_nonnegative = models.Constraint(
        "CHECK(max_quantity_per_ticket >= 0)", "Maximum fuel quantity per ticket cannot be negative."
    )
    _mpg_nonnegative = models.Constraint(
        "CHECK(mpg_min >= 0 AND mpg_max >= 0)", "MPG limits cannot be negative."
    )
    _gph_nonnegative = models.Constraint(
        "CHECK(gph_min >= 0 AND gph_max >= 0)", "GPH limits cannot be negative."
    )

    @api.model
    def _normalize_code(self, value):
        return (value or "").strip().upper().replace(" ", "_")

    @api.model_create_multi
    def create(self, vals_list):
        return super().create([{**vals, "code": self._normalize_code(vals.get("code"))} for vals in vals_list])

    def write(self, vals):
        vals = dict(vals)
        if "code" in vals:
            vals["code"] = self._normalize_code(vals.get("code"))
        return super().write(vals)

    @api.constrains("code", "company_id")
    def _check_code(self):
        for rec in self:
            if not _CODE_RE.fullmatch(rec.code or ""):
                raise ValidationError(_("Fuel Type Code must use 1-32 uppercase letters, numbers, '-' or '_'."))
            domain = [("code", "=", rec.code), ("id", "!=", rec.id)]
            domain.append(("company_id", "=", rec.company_id.id if rec.company_id else False))
            if self.search_count(domain):
                raise ValidationError(_("Fuel Type Code must be unique within its company/shared scope."))

    @api.constrains("mpg_min", "mpg_max", "gph_min", "gph_max")
    def _check_efficiency_ranges(self):
        for rec in self:
            if rec.mpg_min and rec.mpg_max and rec.mpg_min >= rec.mpg_max:
                raise ValidationError(_("Fuel Type MPG minimum must be lower than MPG maximum."))
            if rec.gph_min and rec.gph_max and rec.gph_min >= rec.gph_max:
                raise ValidationError(_("Fuel Type GPH minimum must be lower than GPH maximum."))

    @api.constrains("company_id", "part_id", "cost_code_id", "uom_id")
    def _check_related_scope(self):
        for rec in self:
            if rec.part_id:
                if rec.company_id and rec.part_id.company_id != rec.company_id:
                    raise ValidationError(_("Fuel Inventory Part must belong to the Fuel Type company."))
                if not rec.part_id.uom_id._has_common_reference(rec.uom_id):
                    raise ValidationError(_("Fuel Type UoM must be compatible with the Fuel Part UoM."))
            if rec.cost_code_id and rec.cost_code_id.company_id and rec.company_id and rec.cost_code_id.company_id != rec.company_id:
                raise ValidationError(_("Default Cost Code must belong to the Fuel Type company."))

    def name_get(self):
        return [(rec.id, f"[{rec.code}] {rec.name}") for rec in self]
