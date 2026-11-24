# -*- coding: utf-8 -*-
"""FleetOne Part profile.

Odoo ``product.product`` remains the stockable-product authority.  This model
adds FleetWise-oriented part identity, supplier, low/high-location profiles and
navigation without creating a parallel quantity engine.
"""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError


_PART_STATE_TOKEN = object()


class FleetOnePart(models.Model):
    _name = "fleetone.part"
    _description = "FleetOne Part"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "code, id"

    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
        index=True,
        tracking=True,
    )
    product_id = fields.Many2one(
        "product.product",
        string="Odoo Product",
        required=True,
        ondelete="restrict",
        index=True,
        tracking=True,
        check_company=True,
        domain="[('is_storable', '=', True), ('company_id', 'in', (False, company_id))]",
        help="Canonical Odoo stockable product used by Stock for physical quantities and valuation.",
    )
    code = fields.Char(
        string="Part Code",
        related="product_id.default_code",
        store=True,
        readonly=False,
        index=True,
    )
    name = fields.Char(
        string="Part Description",
        related="product_id.name",
        store=False,
        readonly=False,
        index=False,
    )
    barcode = fields.Char(related="product_id.barcode", store=True, readonly=False)
    uom_id = fields.Many2one("uom.uom", related="product_id.uom_id", store=True)
    category_id = fields.Many2one(
        "product.category", related="product_id.categ_id", store=True, readonly=True
    )
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("active", "Active"),
            ("blocked", "Blocked"),
            ("obsolete", "Obsolete"),
        ],
        required=True,
        default="draft",
        copy=False,
        tracking=True,
        index=True,
    )
    preferred_vendor_id = fields.Many2one(
        "fleetone.vendor",
        string="Preferred Supplier",
        ondelete="restrict",
        tracking=True,
        check_company=True,
        domain="[('company_id', '=', company_id), ('active', '=', True), ('is_parts_supplier', '=', True)]",
    )
    vendor_ids = fields.Many2many(
        "fleetone.vendor",
        "fleetone_part_vendor_rel",
        "part_id",
        "vendor_id",
        string="Approved / Alternate Suppliers",
        domain="[('company_id', '=', company_id), ('active', '=', True), ('is_parts_supplier', '=', True)]",
    )
    component_template_id = fields.Many2one(
        "fleetone.component.template",
        string="Component Template",
        ondelete="restrict",
        tracking=True,
        domain="[('company_id', 'in', (False, company_id)), ('active', '=', True)]",
        help="Optional bridge when this stock part corresponds to a FleetOne component template.",
    )
    manufacturer_part_number = fields.Char(index=True, tracking=True)
    alternate_part_number = fields.Char(index=True, tracking=True)
    notes = fields.Text()

    warranty_days = fields.Integer(
        string="Warranty Days",
        default=0,
        tracking=True,
        help="Maximum calendar days covered after installation/replacement. Zero disables this limit.",
    )
    warranty_distance = fields.Float(
        string="Warranty Distance",
        default=0.0,
        digits=(16, 2),
        tracking=True,
        help="Maximum odometer/distance units covered after installation. Zero disables this limit.",
    )
    warranty_hours = fields.Float(
        string="Warranty Hours",
        default=0.0,
        digits=(16, 2),
        tracking=True,
        help="Maximum operating hours covered after installation. Zero disables this limit.",
    )
    warranty_note = fields.Text(
        string="Warranty Guidance",
        help="Supplier/manufacturer warranty notes used by Repair when evaluating replacement warnings.",
    )

    inventory_master_ids = fields.One2many(
        "fleetone.inventory.master", "part_id", string="Inventory Locations"
    )
    inventory_location_count = fields.Integer(compute="_compute_operational_counts")
    low_stock_location_count = fields.Integer(compute="_compute_operational_counts")
    transaction_count = fields.Integer(compute="_compute_operational_counts")
    quantity_on_hand = fields.Float(
        compute="_compute_quantity_on_hand", digits="Product Unit", string="Total On Hand"
    )

    _product_company_unique = models.Constraint(
        "UNIQUE(product_id, company_id)",
        "An Odoo product can only have one FleetOne Part profile per company.",
    )
    _code_company_unique = models.Constraint(
        "UNIQUE(code, company_id)",
        "FleetOne Part Code must be unique per company.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        trusted_state = self.env.context.get("_fleetone_part_state_token") is _PART_STATE_TOKEN
        for vals in vals_list:
            if vals.get("state", "draft") != "draft" and not trusted_state:
                raise AccessError(_("FleetOne Parts must be created in Draft state."))
        records = super().create(vals_list)
        records._check_part_contract()
        return records

    def write(self, vals):
        trusted_state = self.env.context.get("_fleetone_part_state_token") is _PART_STATE_TOKEN
        if "state" in vals and not trusted_state:
            raise AccessError(_("Part lifecycle must be changed through a controlled action."))

        identity_fields = {"product_id", "company_id", "code"}
        if identity_fields.intersection(vals):
            Transaction = self.env["fleetone.inventory.transaction"]
            for rec in self:
                has_evidence = bool(
                    rec.state != "draft"
                    or rec.inventory_master_ids
                    or Transaction.search_count([("part_id", "=", rec.id)], limit=1)
                )
                if has_evidence:
                    raise AccessError(
                        _("Part Product, Company and Part Code are locked after activation or inventory evidence exists.")
                    )
        res = super().write(vals)
        self._check_part_contract()
        return res

    @api.constrains("product_id", "company_id", "preferred_vendor_id", "vendor_ids", "component_template_id", "warranty_days", "warranty_distance", "warranty_hours")
    def _check_part_contract(self):
        for rec in self:
            if rec.warranty_days < 0 or rec.warranty_distance < 0 or rec.warranty_hours < 0:
                raise ValidationError(_("Part warranty limits cannot be negative."))
            if not rec.product_id.active:
                raise ValidationError(_("A FleetOne Part requires an active Odoo Product."))
            if not rec.product_id.is_storable:
                raise ValidationError(_("A FleetOne Part requires an Odoo product with Track Inventory enabled."))
            if not (rec.product_id.default_code or "").strip():
                raise ValidationError(_("A FleetOne Part requires an Odoo Internal Reference / Part Code."))
            product_company = rec.product_id.company_id
            if product_company and product_company != rec.company_id:
                raise ValidationError(_("Part and Odoo Product must belong to the same company."))
            if rec.preferred_vendor_id:
                if not rec.preferred_vendor_id.active:
                    raise ValidationError(_("Preferred Supplier must be active."))
                if rec.preferred_vendor_id.company_id != rec.company_id:
                    raise ValidationError(_("Preferred Supplier must belong to the Part company."))
                if not rec.preferred_vendor_id.is_parts_supplier:
                    raise ValidationError(_("Preferred Supplier must be qualified as a Parts Supplier."))
            wrong_vendors = rec.vendor_ids.filtered(
                lambda vendor: (
                    not vendor.active
                    or vendor.company_id != rec.company_id
                    or not vendor.is_parts_supplier
                )
            )
            if wrong_vendors:
                raise ValidationError(_("All Part suppliers must be active company-compatible Parts Suppliers."))
            if rec.component_template_id:
                if not rec.component_template_id.active:
                    raise ValidationError(_("Component Template must be active."))
                if rec.component_template_id.company_id and rec.component_template_id.company_id != rec.company_id:
                    raise ValidationError(_("Component Template must belong to the Part company."))
                if rec.component_template_id.product_id and rec.component_template_id.product_id != rec.product_id:
                    raise ValidationError(
                        _("Component Template product must match the Part's Odoo Product.")
                    )

    @api.depends("inventory_master_ids")
    def _compute_operational_counts(self):
        Transaction = self.env["fleetone.inventory.transaction"]
        for rec in self:
            rec.inventory_location_count = len(rec.inventory_master_ids)
            rec.low_stock_location_count = len(rec.inventory_master_ids.filtered("is_low_stock"))
            rec.transaction_count = Transaction.search_count([("part_id", "=", rec.id)])

    def _compute_quantity_on_hand(self):
        Quant = self.env["stock.quant"]
        for rec in self:
            grouped = Quant.read_group(
                [
                    ("product_id", "=", rec.product_id.id),
                    ("location_id.usage", "=", "internal"),
                    "|",
                    ("company_id", "=", False),
                    ("company_id", "=", rec.company_id.id),
                ],
                ["quantity:sum"],
                [],
            )
            rec.quantity_on_hand = grouped[0]["quantity"] if grouped else 0.0

    def _set_state(self, new_state):
        return self.with_context(_fleetone_part_state_token=_PART_STATE_TOKEN).write({"state": new_state})

    def _require_manager(self):
        if not self.env.user.has_group("fleetone_inventory.group_fleetone_inventory_manager"):
            raise AccessError(_("FleetOne Inventory Manager access is required."))

    def unlink(self):
        Transaction = self.env["fleetone.inventory.transaction"]
        for rec in self:
            if (
                rec.state != "draft"
                or rec.inventory_master_ids
                or Transaction.search_count([("part_id", "=", rec.id)], limit=1)
            ):
                raise ValidationError(
                    _("A Part with lifecycle or inventory evidence must be marked Obsolete, not deleted.")
                )
        return super().unlink()

    def action_activate(self):
        self._require_manager()
        for rec in self:
            if rec.state not in ("draft", "blocked"):
                raise ValidationError(_("Only Draft or Blocked Parts can be activated."))
            rec._check_part_contract()
            rec._set_state("active")
        return True

    def action_block(self):
        self._require_manager()
        for rec in self:
            if rec.state != "active":
                raise ValidationError(_("Only Active Parts can be blocked."))
            rec._set_state("blocked")
        return True

    def action_mark_obsolete(self):
        self._require_manager()
        self._set_state("obsolete")
        return True

    def action_view_product(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Product"),
            "res_model": "product.product",
            "res_id": self.product_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_view_inventory_locations(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Inventory Locations"),
            "res_model": "fleetone.inventory.master",
            "view_mode": "list,form",
            "domain": [("part_id", "=", self.id)],
            "context": {"default_part_id": self.id, "default_company_id": self.company_id.id},
        }

    def action_view_quants(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("On Hand by Location"),
            "res_model": "stock.quant",
            "view_mode": "list,form",
            "domain": [("product_id", "=", self.product_id.id), ("location_id.usage", "=", "internal")],
            "context": {"search_default_internal_loc": 1},
        }

    def action_view_stock_moves(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Stock Moves"),
            "res_model": "stock.move",
            "view_mode": "list,form",
            "domain": [("product_id", "=", self.product_id.id)],
        }

    def action_view_transactions(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Inventory Transactions"),
            "res_model": "fleetone.inventory.transaction",
            "view_mode": "list,form",
            "domain": [("part_id", "=", self.id)],
        }

