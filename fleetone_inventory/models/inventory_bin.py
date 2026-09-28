# -*- coding: utf-8 -*-

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class FleetOneInventoryBin(models.Model):
    _name = "fleetone.inventory.bin"
    _description = "FleetOne Inventory Bin / Shelf"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "location_id, sequence, code, id"

    active = fields.Boolean(default=True, tracking=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
        index=True,
        tracking=True,
    )
    location_id = fields.Many2one(
        "stock.location",
        string="Inventory Location",
        required=True,
        ondelete="restrict",
        index=True,
        tracking=True,
        check_company=True,
        domain="[('usage', '=', 'internal'), ('company_id', 'in', (False, company_id))]",
    )
    code = fields.Char(
        string="Bin / Shelf Code",
        required=True,
        copy=False,
        index=True,
        tracking=True,
    )
    name = fields.Char(string="Description", required=True, tracking=True)
    aisle = fields.Char()
    rack = fields.Char()
    shelf = fields.Char()
    notes = fields.Text()
    inventory_master_count = fields.Integer(
        compute="_compute_inventory_master_count",
        string="Parts",
    )

    _location_code_unique = models.Constraint(
        "UNIQUE(location_id, code)",
        "Bin / Shelf Code must be unique inside an inventory location.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("code"):
                vals["code"] = vals["code"].strip().upper()
        records = super().create(vals_list)
        records._check_location_company()
        return records

    def write(self, vals):
        if vals.get("code"):
            vals["code"] = vals["code"].strip().upper()
        res = super().write(vals)
        self._check_location_company()
        return res

    @api.constrains("company_id", "location_id")
    def _check_location_company(self):
        for rec in self:
            location = rec.location_id
            if not location.active:
                raise ValidationError(_("Bin location must be active."))
            if location.usage != "internal":
                raise ValidationError(_("Bin location must be an internal Odoo stock location."))
            if not location.fleetone_inventory_enabled:
                raise ValidationError(
                    _("Bin location must be enabled as a FleetOne Inventory Location.")
                )
            if location.company_id and location.company_id != rec.company_id:
                raise ValidationError(
                    _("Bin location must belong to the same company as the Bin.")
                )

    def _compute_inventory_master_count(self):
        grouped = self.env["fleetone.inventory.master"].read_group(
            [("bin_id", "in", self.ids)],
            ["bin_id"],
            ["bin_id"],
        )
        counts = {row["bin_id"][0]: row["bin_id_count"] for row in grouped if row["bin_id"]}
        for rec in self:
            rec.inventory_master_count = counts.get(rec.id, 0)

    def unlink(self):
        for rec in self:
            if rec.inventory_master_count:
                raise ValidationError(
                    _("A Bin / Shelf used by Inventory Master profiles must be archived, not deleted.")
                )
        return super().unlink()

    def action_view_parts(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Inventory by Bin"),
            "res_model": "fleetone.inventory.master",
            "view_mode": "list,form",
            "domain": [("bin_id", "=", self.id)],
            "context": {"default_bin_id": self.id, "default_location_id": self.location_id.id},
        }

