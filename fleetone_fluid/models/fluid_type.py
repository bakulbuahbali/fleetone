# -*- coding: utf-8 -*-
"""FleetOne non-fuel Fluid Type master."""

import re

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


_CODE_RE = re.compile(r"^[A-Z0-9][A-Z0-9_-]{0,31}$")


class FleetOneFluidType(models.Model):
    _name = "fleetone.fluid.type"
    _description = "FleetOne Fluid Type"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, code, id"

    name = fields.Char(required=True, translate=True, tracking=True, index="trigram")
    code = fields.Char(required=True, tracking=True, index=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True, tracking=True)
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        index=True,
        default=lambda self: self.env.company,
        ondelete="cascade",
        help="Leave empty for a shared Fluid Type available to all allowed companies.",
    )
    category = fields.Selection(
        [
            ("engine_oil", "Engine Oil"),
            ("transmission", "Transmission Fluid"),
            ("coolant", "Coolant"),
            ("hydraulic", "Hydraulic Fluid"),
            ("gear_oil", "Gear / Differential Oil"),
            ("brake", "Brake Fluid"),
            ("grease", "Grease / Lubricant"),
            ("def", "DEF / Urea"),
            ("washer", "Washer Fluid"),
            ("other", "Other Non-Fuel Fluid"),
        ],
        required=True,
        default="other",
        tracking=True,
        index=True,
    )
    uom_id = fields.Many2one(
        "uom.uom",
        string="Default UoM",
        required=True,
        ondelete="restrict",
        tracking=True,
    )
    default_part_id = fields.Many2one(
        "fleetone.part",
        string="Default Inventory Part",
        ondelete="restrict",
        tracking=True,
        domain="[('state', '=', 'active'), ('company_id', '=', company_id)]",
        help="Optional default FleetOne Part when the fluid is issued from managed stock.",
    )
    integration_mode = fields.Selection(
        [
            ("stock", "Issue from Inventory"),
            ("external", "External / Non-Stock Consumption"),
        ],
        required=True,
        default="stock",
        tracking=True,
        help="Fuel-tank and pump management is intentionally owned by fleetone_fuel (#15), not this master.",
    )
    cost_code_id = fields.Many2one(
        "fleetone.cost.code",
        string="Default Cost Code",
        ondelete="restrict",
        tracking=True,
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id), ('applies_to_fluid', '=', True)]",
    )
    meter_required = fields.Boolean(
        default=True,
        tracking=True,
        help="Require a Unit meter snapshot before this Fluid Ticket can be validated.",
    )
    max_quantity_per_ticket = fields.Float(
        digits="Product Unit",
        help="Optional quantity outlier threshold. Zero disables this rule.",
    )
    minimum_meter_delta = fields.Float(
        digits=(16, 4),
        help="Optional minimum distance/hour delta between comparable posted tickets. Zero disables the rule.",
    )
    max_consumption_per_100 = fields.Float(
        digits=(16, 6),
        help="Optional fluid quantity per 100 meter-units threshold. Zero disables this rule.",
    )
    notes = fields.Text()

    _code_company_unique = models.Constraint(
        "UNIQUE(code, company_id)",
        "Fluid Type Code must be unique within its company/shared scope.",
    )
    _max_quantity_nonnegative = models.Constraint(
        "CHECK(max_quantity_per_ticket >= 0)",
        "Maximum Quantity per Ticket cannot be negative.",
    )
    _minimum_meter_delta_nonnegative = models.Constraint(
        "CHECK(minimum_meter_delta >= 0)",
        "Minimum Meter Delta cannot be negative.",
    )
    _max_consumption_nonnegative = models.Constraint(
        "CHECK(max_consumption_per_100 >= 0)",
        "Maximum Consumption per 100 units cannot be negative.",
    )

    @api.model
    def _normalize_code(self, value):
        return (value or "").strip().upper().replace(" ", "_")

    @api.model_create_multi
    def create(self, vals_list):
        cleaned = []
        for source in vals_list:
            vals = dict(source)
            vals["code"] = self._normalize_code(vals.get("code"))
            cleaned.append(vals)
        return super().create(cleaned)

    def write(self, vals):
        vals = dict(vals)
        if "code" in vals:
            vals["code"] = self._normalize_code(vals.get("code"))
        return super().write(vals)

    @api.constrains("code", "company_id")
    def _check_code_format(self):
        for record in self:
            if not _CODE_RE.fullmatch(record.code or ""):
                raise ValidationError(
                    _("Fluid Type Code must use 1-32 uppercase letters, numbers, '-' or '_'.")
                )
            # PostgreSQL UNIQUE treats NULL company values as distinct.  This
            # explicit ORM check keeps shared master codes unique as well.
            domain = [("code", "=", record.code), ("id", "!=", record.id)]
            if record.company_id:
                domain.append(("company_id", "=", record.company_id.id))
            else:
                domain.append(("company_id", "=", False))
            if self.search_count(domain):
                raise ValidationError(
                    _("Fluid Type Code must be unique within its company/shared scope.")
                )

    @api.constrains("company_id", "default_part_id", "cost_code_id", "uom_id")
    def _check_related_company_and_uom(self):
        for record in self:
            if record.default_part_id:
                if record.company_id and record.default_part_id.company_id != record.company_id:
                    raise ValidationError(_("Default Inventory Part must belong to the Fluid Type company."))
                # Odoo 19 UoM compatibility is determined through the common-reference
                # hierarchy; the legacy category_id API no longer exists on uom.uom.
                if not record.default_part_id.uom_id._has_common_reference(record.uom_id):
                    raise ValidationError(_("Default Fluid UoM must be compatible with the Inventory Part UoM."))
            if record.cost_code_id and record.cost_code_id.company_id and record.company_id:
                if record.cost_code_id.company_id != record.company_id:
                    raise ValidationError(_("Default Cost Code must belong to the Fluid Type company."))

    def name_get(self):
        return [(record.id, f"[{record.code}] {record.name}") for record in self]


