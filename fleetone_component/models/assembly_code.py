# -*- coding: utf-8 -*-
"""FleetWise-compatible Assembly Code master.

An Assembly is a major physical subsystem of a Unit (ENGINE, TRANSMISSION,
BODY, HYDRAULICS, etc.).  It is intentionally NOT a Component Category.
Component Category remains the classification hierarchy for component masters.
"""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError


class FleetOneAssemblyCode(models.Model):
    _name = "fleetone.assembly.code"
    _description = "FleetOne Assembly Code"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, code, name, id"

    active = fields.Boolean(default=True, tracking=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
        index=True,
        tracking=True,
    )
    code = fields.Char(required=True, index=True, tracking=True)
    name = fields.Char(required=True, tracking=True, translate=True)
    description = fields.Text(translate=True)
    repair_scope_note = fields.Text(
        string="Repair Scope Guidance",
        help=(
            "Human guidance for when this Assembly should be selected on a Repair Code "
            "or Repair Job. This is guidance only; it does not replace Repair workflow."
        ),
    )

    _code_company_unique = models.Constraint(
        "UNIQUE(company_id, code)",
        "Assembly Code must be unique per company.",
    )

    def _require_manager(self):
        if not self.env.user.has_group("fleetone_component.group_fleetone_component_manager"):
            raise AccessError(_("FleetOne Component Manager access is required to maintain Assembly Codes."))
        return True

    @api.constrains("code", "name")
    def _check_identity(self):
        for record in self:
            if not (record.code or "").strip():
                raise ValidationError(_("Assembly Code is required."))
            if not (record.name or "").strip():
                raise ValidationError(_("Assembly Name is required."))

    @api.model_create_multi
    def create(self, vals_list):
        self._require_manager()
        clean = []
        for source in vals_list:
            vals = dict(source)
            if vals.get("code"):
                vals["code"] = vals["code"].strip().upper()
            if vals.get("name"):
                vals["name"] = vals["name"].strip()
            clean.append(vals)
        return super().create(clean)

    def write(self, vals):
        self._require_manager()
        vals = dict(vals)
        if vals.get("code"):
            vals["code"] = vals["code"].strip().upper()
        if vals.get("name"):
            vals["name"] = vals["name"].strip()
        return super().write(vals)

    def unlink(self):
        self._require_manager()
        # References from later addons are protected by ondelete='restrict'.
        return super().unlink()

    def action_archive(self):
        self._require_manager()
        self.write({"active": False})
        return True

    def action_restore(self):
        self._require_manager()
        self.write({"active": True})
        return True



