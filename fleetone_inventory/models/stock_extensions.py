# -*- coding: utf-8 -*-
"""Small Odoo Stock bridges owned by FleetOne Inventory.

These fields never bypass Odoo stock reservation/valuation.  They only add
FleetOne classification, source navigation and the neutral vehicle reference
needed by later named owners.
"""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError


_STOCK_DOCUMENT_LINK_TOKEN = object()


class StockLocation(models.Model):
    _inherit = "stock.location"

    fleetone_inventory_enabled = fields.Boolean(
        string="FleetOne Inventory Location",
        help="Marks an internal location as available for FleetOne Part inventory profiles and transactions.",
    )
    fleetone_inventory_code = fields.Char(string="FleetOne Inventory Code", index=True)
    fleetone_location_id = fields.Many2one(
        "fleetone.location",
        string="FleetOne Location",
        ondelete="restrict",
        help="Optional bridge to FleetOne Location Code / shop / yard master.",
    )
    fleetone_inventory_bin_ids = fields.One2many(
        "fleetone.inventory.bin", "location_id", string="FleetOne Bins / Shelves"
    )
    fleetone_inventory_profile_count = fields.Integer(compute="_compute_fleetone_inventory_profile_count")

    # Vehicle-yard intent from the original Unit stock handoff is retained as
    # location metadata only.  The transfer workflow remains owned by #16.
    vehicle_yard = fields.Boolean(string="Vehicle Yard")
    vehicle_yard_code = fields.Char(string="Vehicle Yard Code", index=True)
    vehicle_yard_manager_id = fields.Many2one("res.users", string="Yard Manager")

    _fleetone_inventory_code_company_unique = models.Constraint(
        "UNIQUE(company_id, fleetone_inventory_code)",
        "FleetOne Inventory Code must be unique per company.",
    )

    @api.constrains("fleetone_inventory_enabled", "usage", "company_id", "fleetone_location_id")
    def _check_fleetone_inventory_location(self):
        for rec in self:
            if rec.fleetone_inventory_enabled and rec.usage != "internal":
                raise ValidationError(_("A FleetOne Inventory Location must be an internal Odoo stock location."))
            if rec.fleetone_location_id and rec.fleetone_location_id.company_id and rec.company_id:
                if rec.fleetone_location_id.company_id != rec.company_id:
                    raise ValidationError(_("FleetOne Location and Odoo Stock Location must belong to the same company."))

    def _compute_fleetone_inventory_profile_count(self):
        Master = self.env["fleetone.inventory.master"]
        for rec in self:
            rec.fleetone_inventory_profile_count = Master.search_count([("location_id", "=", rec.id)])

    def write(self, vals):
        location_contract_change = (
            vals.get("fleetone_inventory_enabled") is False
            or vals.get("active") is False
            or ("usage" in vals and vals.get("usage") != "internal")
            or "company_id" in vals
        )
        if location_contract_change:
            mapped = self.env["fleetone.location"].search_count([
                ("fleetone_inventory_source_location_id", "in", self.ids)], limit=1)
            if mapped:
                raise ValidationError(_("This stock location is mapped as an operational Inventory Source. Remove the mapping first."))
            Master = self.env["fleetone.inventory.master"]
            for location in self:
                active_profiles = Master.search_count([
                    ("location_id", "=", location.id),
                    ("active", "=", True),
                ], limit=1)
                if active_profiles:
                    raise ValidationError(
                        _(
                            "A stock location with active FleetOne Inventory Master profiles cannot be "
                            "disabled, archived, moved to another company, or changed away from Internal usage. "
                            "Archive or relocate those profiles first."
                        )
                    )
        if vals.get("fleetone_inventory_code"):
            vals["fleetone_inventory_code"] = vals["fleetone_inventory_code"].strip().upper()
        return super().write(vals)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("fleetone_inventory_code"):
                vals["fleetone_inventory_code"] = vals["fleetone_inventory_code"].strip().upper()
        return super().create(vals_list)

    def action_view_fleetone_inventory_profiles(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Inventory Profiles"),
            "res_model": "fleetone.inventory.master",
            "view_mode": "list,form",
            "domain": [("location_id", "=", self.id)],
            "context": {"default_location_id": self.id, "default_company_id": self.company_id.id or self.env.company.id},
        }


class StockMove(models.Model):
    _inherit = "stock.move"

    fleetone_part_id = fields.Many2one(
        "fleetone.part",
        string="FleetOne Part",
        index=True,
        ondelete="set null",
        check_company=True,
        help="Optional FleetOne Part profile corresponding to this Odoo stock move.",
    )

    # The completed Component addon already owns ``fleetone_vehicle_id`` on
    # stock.move.  Keep the original Vehicle handoff API as a compatibility alias.
    fleet_vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Fleet Vehicle (Compatibility)",
        related="fleetone_vehicle_id",
        readonly=False,
        store=True,
        index=True,
    )

    @api.constrains("fleetone_part_id", "product_id", "company_id")
    def _check_fleetone_part_product(self):
        for move in self:
            if move.fleetone_part_id:
                if move.fleetone_part_id.product_id != move.product_id:
                    raise ValidationError(_("FleetOne Part must match the Stock Move product."))
                if move.company_id and move.fleetone_part_id.company_id != move.company_id:
                    raise ValidationError(_("FleetOne Part must belong to the Stock Move company."))


class StockPicking(models.Model):
    _inherit = "stock.picking"

    fleetone_quick_receive_id = fields.Many2one(
        "fleetone.inventory.quick.receive",
        string="FleetOne Quick Receive",
        index=True,
        readonly=True,
        copy=False,
        ondelete="set null",
    )
    fleetone_return_id = fields.Many2one(
        "fleetone.inventory.return",
        string="FleetOne Vendor Return",
        index=True,
        readonly=True,
        copy=False,
        ondelete="set null",
    )
    fleetone_vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="FleetOne Vehicle",
        index=True,
        ondelete="set null",
        help="Neutral future-safe vehicle reference. Transfer/repair workflow remains with its named addon owner.",
    )
    fleet_vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Fleet Vehicle (Compatibility)",
        related="fleetone_vehicle_id",
        readonly=False,
        store=True,
        index=True,
    )


    @api.model_create_multi
    def create(self, vals_list):
        protected = {"fleetone_quick_receive_id", "fleetone_return_id"}
        trusted = self.env.context.get("_fleetone_inventory_stock_link_token") is _STOCK_DOCUMENT_LINK_TOKEN
        if not trusted and any(protected.intersection(vals) for vals in vals_list):
            raise AccessError(_("FleetOne inventory document links are controlled by the owner workflow."))
        return super().create(vals_list)

    def write(self, vals):
        protected = {"fleetone_quick_receive_id", "fleetone_return_id"}
        trusted = self.env.context.get("_fleetone_inventory_stock_link_token") is _STOCK_DOCUMENT_LINK_TOKEN
        if protected.intersection(vals) and not trusted:
            raise AccessError(_("FleetOne inventory document links are controlled by the owner workflow."))
        return super().write(vals)

    def action_open_fleetone_inventory_document(self):
        self.ensure_one()
        if self.fleetone_quick_receive_id:
            return {
                "type": "ir.actions.act_window",
                "res_model": "fleetone.inventory.quick.receive",
                "res_id": self.fleetone_quick_receive_id.id,
                "view_mode": "form",
            }
        if self.fleetone_return_id:
            return {
                "type": "ir.actions.act_window",
                "res_model": "fleetone.inventory.return",
                "res_id": self.fleetone_return_id.id,
                "view_mode": "form",
            }
        return False

