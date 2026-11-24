# -*- coding: utf-8 -*-
"""FleetWise-style inventory master profile per Part and internal location.

Physical quantities are read from Odoo ``stock.quant``.  This model owns only
FleetOne replenishment/bin policy and derived operational visibility.
"""

import math

from odoo import api, fields, models, _
from odoo.addons.fleetone_base.tools.domain import boolean_domain
from odoo.exceptions import AccessError, ValidationError


_INVENTORY_MASTER_OWNER_TOKEN = object()


class FleetOneInventoryMaster(models.Model):
    _name = "fleetone.inventory.master"
    _description = "FleetOne Inventory Master"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "location_id, part_id"
    _rec_name = "part_id"

    active = fields.Boolean(default=True, tracking=True)
    company_id = fields.Many2one(
        "res.company", required=True, default=lambda self: self.env.company, index=True, tracking=True
    )
    part_id = fields.Many2one(
        "fleetone.part", required=True, ondelete="restrict", index=True, tracking=True, check_company=True,
        domain="[('company_id', '=', company_id), ('state', '!=', 'obsolete')]",
    )
    product_id = fields.Many2one("product.product", related="part_id.product_id", store=True, index=True)
    location_id = fields.Many2one(
        "stock.location", required=True, ondelete="restrict", index=True, tracking=True,
        domain="[('usage', '=', 'internal'), ('company_id', 'in', (False, company_id))]",
    )
    warehouse_id = fields.Many2one("stock.warehouse", related="location_id.warehouse_id", store=True)
    bin_id = fields.Many2one(
        "fleetone.inventory.bin", string="Bin / Shelf", ondelete="restrict", tracking=True,
        domain="[('location_id', '=', location_id), ('company_id', '=', company_id), ('active', '=', True)]",
    )
    preferred_vendor_id = fields.Many2one(
        "fleetone.vendor", string="Primary Supplier", ondelete="restrict", tracking=True, check_company=True,
        domain="[('company_id', '=', company_id), ('active', '=', True), ('is_parts_supplier', '=', True)]",
    )
    alternate_vendor_id = fields.Many2one(
        "fleetone.vendor", string="Alternate Supplier", ondelete="restrict", tracking=True, check_company=True,
        domain="[('company_id', '=', company_id), ('active', '=', True), ('is_parts_supplier', '=', True)]",
    )
    low_level = fields.Float(string="Low Level", digits="Product Unit", default=0.0, tracking=True)
    high_level = fields.Float(string="High Level", digits="Product Unit", default=0.0, tracking=True)
    minimum_order_qty = fields.Float(string="Minimum Reorder Qty", digits="Product Unit", default=0.0, tracking=True)
    average_cost = fields.Float(
        string="FleetWise Average Cost",
        digits="Product Price",
        readonly=True,
        tracking=True,
        help="Operational location-level weighted average cost. Odoo financial stock valuation remains authoritative for accounting.",
    )
    cost_quantity_basis = fields.Float(
        string="Cost Quantity Basis",
        digits="Product Unit",
        readonly=True,
        help="Quantity basis used by the most recent controlled FleetOne weighted-average cost calculation.",
    )
    notes = fields.Text()

    quantity_on_hand = fields.Float(compute="_compute_stock_snapshot", digits="Product Unit", string="On Hand")
    reserved_quantity = fields.Float(compute="_compute_stock_snapshot", digits="Product Unit", string="Reserved")
    available_quantity = fields.Float(compute="_compute_stock_snapshot", digits="Product Unit", string="Available")
    incoming_quantity = fields.Float(compute="_compute_stock_snapshot", digits="Product Unit", string="Incoming")
    outgoing_quantity = fields.Float(compute="_compute_stock_snapshot", digits="Product Unit", string="Outgoing")
    forecast_quantity = fields.Float(compute="_compute_stock_snapshot", digits="Product Unit", string="Forecast")
    unit_cost = fields.Float(compute="_compute_stock_snapshot", digits="Product Price", string="FleetWise Average Cost (Compatibility)")
    stock_value = fields.Monetary(compute="_compute_stock_snapshot", currency_field="currency_id", string="Indicative Stock Value")
    currency_id = fields.Many2one("res.currency", related="company_id.currency_id")
    is_low_stock = fields.Boolean(compute="_compute_stock_snapshot", search="_search_is_low_stock", string="Low Stock")
    suggested_order_qty = fields.Float(compute="_compute_stock_snapshot", digits="Product Unit", string="Suggested Reorder")
    transaction_count = fields.Integer(compute="_compute_transaction_count")

    _part_location_company_unique = models.Constraint(
        "UNIQUE(part_id, location_id, company_id)",
        "A Part can only have one Inventory Master profile per location and company.",
    )
    _nonnegative_low = models.Constraint(
        "CHECK(low_level >= 0)", "Low Level cannot be negative."
    )
    _nonnegative_high = models.Constraint(
        "CHECK(high_level >= 0)", "High Level cannot be negative."
    )
    _nonnegative_min_order = models.Constraint(
        "CHECK(minimum_order_qty >= 0)", "Minimum Reorder Qty cannot be negative."
    )


    @api.model_create_multi
    def create(self, vals_list):
        trusted_owner = self.env.context.get("_fleetone_inventory_master_owner_token") is _INVENTORY_MASTER_OWNER_TOKEN
        if not trusted_owner and not self.env.user.has_group(
            "fleetone_inventory.group_fleetone_inventory_manager"
        ):
            raise AccessError(_("FleetOne Inventory Manager access is required to create Inventory Master profiles."))
        if not trusted_owner and any(
            {"average_cost", "cost_quantity_basis"}.intersection(vals) for vals in vals_list
        ):
            raise AccessError(_("Inventory cost snapshots are controlled by FleetOne inventory workflows."))

        Quant = self.env["stock.quant"]
        for vals in vals_list:
            company = self.env["res.company"].browse(vals.get("company_id")) if vals.get("company_id") else self.env.company
            vals.setdefault("low_level", company.fleetone_inventory_default_low_level)
            vals.setdefault("high_level", company.fleetone_inventory_default_high_level)
            part = self.env["fleetone.part"].browse(vals.get("part_id"))
            location = self.env["stock.location"].browse(vals.get("location_id"))
            if part and location:
                vals.setdefault("average_cost", part.product_id.with_company(company).standard_price)
                quants = Quant.search([
                    ("product_id", "=", part.product_id.id),
                    ("location_id", "child_of", location.id),
                    ("location_id.usage", "=", "internal"),
                    ("company_id", "=", company.id),
                ])
                vals.setdefault("cost_quantity_basis", sum(quants.mapped("quantity")))
        return super().create(vals_list)

    def write(self, vals):
        trusted_owner = self.env.context.get("_fleetone_inventory_master_owner_token") is _INVENTORY_MASTER_OWNER_TOKEN
        if trusted_owner:
            allowed = {"average_cost", "cost_quantity_basis"}
            if set(vals) - allowed:
                raise AccessError(_("Controlled inventory cost updates may only change cost snapshot fields."))
            return super().write(vals)
        if not self.env.su and not self.env.user.has_group("fleetone_inventory.group_fleetone_inventory_manager"):
            raise AccessError(_("FleetOne Inventory Manager access is required to maintain Inventory Master profiles."))
        if {"average_cost", "cost_quantity_basis"}.intersection(vals):
            raise AccessError(_("Inventory cost snapshots can only be changed by controlled inventory transactions."))
        return super().write(vals)

    @api.model
    def get_or_create_controlled_profile(self, part, location, preferred_vendor=False, token=None):
        """Return the canonical Part/location profile for owner workflows.

        Later FleetOne inventory transaction owners may call this service only
        from in-process Python and must pass the exact owner token.
        """
        if token is not _INVENTORY_MASTER_OWNER_TOKEN:
            raise AccessError(_("Invalid Inventory Master owner capability."))
        part = part.exists()
        location = location.exists()
        if not part or not location:
            raise ValidationError(_("Part and inventory location are required."))
        if not self.env.su and part.company_id not in self.env.companies:
            raise AccessError(_("Inventory profile company is outside your allowed companies."))
        self.env.cr.execute("SELECT pg_advisory_xact_lock(hashtext(%s), hashtext(%s))",
                            ("fleetone.inventory.profile", "%s:%s:%s" % (part.company_id.id, part.id, location.id)))
        profile = self.with_context(active_test=False).search([
            ("part_id", "=", part.id),
            ("location_id", "=", location.id),
            ("company_id", "=", part.company_id.id),
        ], limit=1)
        if profile:
            if not profile.active:
                raise ValidationError(_("The Inventory Master profile is archived. Restore it before posting."))
            return profile
        vals = {
            "company_id": part.company_id.id,
            "part_id": part.id,
            "location_id": location.id,
        }
        if preferred_vendor and preferred_vendor.company_id == part.company_id:
            vals["preferred_vendor_id"] = preferred_vendor.id
        return self.with_context(
            _fleetone_inventory_master_owner_token=_INVENTORY_MASTER_OWNER_TOKEN
        ).create(vals)

    def _lock_cost_profile(self):
        self.check_access("read")
        self.flush_recordset()
        for profile in self.sorted("id"):
            self.env.cr.execute("SELECT pg_advisory_xact_lock(hashtext(%s), hashtext(%s))",
                                ("fleetone.inventory.profile", "%s:%s:%s" % (profile.company_id.id, profile.part_id.id, profile.location_id.id)))
        self.invalidate_recordset()
        return True

    @api.model
    def _weighted_cost_after_receipt(self, old_quantity, old_cost, incoming_quantity, incoming_cost):
        if any(not math.isfinite(value) or value < 0 for value in
               (old_quantity, old_cost, incoming_quantity, incoming_cost)):
            raise ValidationError(_("Weighted cost quantities and costs must be finite and non-negative."))
        total = old_quantity + incoming_quantity
        return ((old_quantity * old_cost + incoming_quantity * incoming_cost) / total) if total else 0.0

    def apply_controlled_average_cost(self, new_cost, quantity_basis, token=None):
        if token is not _INVENTORY_MASTER_OWNER_TOKEN:
            raise AccessError(_("Invalid Inventory Master cost-update capability."))
        if not math.isfinite(new_cost) or not math.isfinite(quantity_basis) or new_cost < 0 or quantity_basis < 0:
            raise ValidationError(_("Average cost and cost quantity basis cannot be negative."))
        return self.with_context(
            _fleetone_inventory_master_owner_token=_INVENTORY_MASTER_OWNER_TOKEN
        ).write({
            "average_cost": new_cost,
            "cost_quantity_basis": quantity_basis,
        })

    def unlink(self):
        for rec in self:
            if rec.quantity_on_hand or rec.transaction_count:
                raise ValidationError(
                    _("Inventory Master profiles with stock or transaction history must be archived, not deleted.")
                )
        return super().unlink()

    @api.constrains(
        "low_level", "high_level", "company_id", "part_id", "location_id",
        "bin_id", "preferred_vendor_id", "alternate_vendor_id"
    )
    def _check_inventory_profile(self):
        for rec in self:
            if rec.high_level and rec.high_level < rec.low_level:
                raise ValidationError(_("High Level must be greater than or equal to Low Level."))
            if rec.part_id.company_id != rec.company_id:
                raise ValidationError(_("Part and Inventory Master must belong to the same company."))
            if not rec.location_id.active:
                raise ValidationError(_("Inventory Master requires an active stock location."))
            if rec.location_id.usage != "internal":
                raise ValidationError(_("Inventory Master requires an internal stock location."))
            if not rec.location_id.fleetone_inventory_enabled:
                raise ValidationError(_("Enable FleetOne Inventory on the selected Odoo Stock Location first."))
            if rec.part_id.state == "obsolete":
                raise ValidationError(_("Obsolete Parts cannot receive new Inventory Master profiles."))
            if rec.location_id.company_id and rec.location_id.company_id != rec.company_id:
                raise ValidationError(_("Inventory location must belong to the Inventory Master company."))
            if rec.bin_id and rec.bin_id.location_id != rec.location_id:
                raise ValidationError(_("Bin / Shelf must belong to the selected inventory location."))
            for vendor, label in (
                (rec.preferred_vendor_id, _("Primary Supplier")),
                (rec.alternate_vendor_id, _("Alternate Supplier")),
            ):
                if vendor and (
                    not vendor.active
                    or vendor.company_id != rec.company_id
                    or not vendor.is_parts_supplier
                ):
                    raise ValidationError(_("%(label)s must be an active company-compatible Parts Supplier.", label=label))
            if rec.preferred_vendor_id and rec.alternate_vendor_id and rec.preferred_vendor_id == rec.alternate_vendor_id:
                raise ValidationError(_("Primary and Alternate Supplier must be different."))

    def _compute_stock_snapshot(self):
        Quant = self.env["stock.quant"]
        for rec in self:
            quants = Quant.search([
                ("product_id", "=", rec.product_id.id),
                ("location_id", "child_of", rec.location_id.id),
                ("location_id.usage", "=", "internal"),
                ("company_id", "=", rec.company_id.id),
            ])
            on_hand = sum(quants.mapped("quantity"))
            reserved = sum(quants.mapped("reserved_quantity"))
            available = on_hand - reserved
            product_ctx = rec.product_id.with_company(rec.company_id).with_context(location=rec.location_id.id)
            incoming = product_ctx.incoming_qty
            outgoing = product_ctx.outgoing_qty
            forecast = product_ctx.virtual_available
            unit_cost = rec.average_cost
            is_low = bool(rec.low_level > 0 and on_hand <= rec.low_level)
            suggested = 0.0
            if is_low and rec.high_level > 0:
                suggested = max(rec.high_level - forecast, 0.0)
                if suggested and rec.minimum_order_qty:
                    suggested = max(suggested, rec.minimum_order_qty)
            rec.quantity_on_hand = on_hand
            rec.reserved_quantity = reserved
            rec.available_quantity = available
            rec.incoming_quantity = incoming
            rec.outgoing_quantity = outgoing
            rec.forecast_quantity = forecast
            rec.unit_cost = unit_cost
            rec.stock_value = on_hand * unit_cost
            rec.is_low_stock = is_low
            rec.suggested_order_qty = suggested

    def _search_is_low_stock(self, operator, value):
        candidates = self.search([("low_level", ">", 0)])
        low_ids = candidates.filtered(lambda rec: rec.is_low_stock).ids
        return boolean_domain(operator, value, [("id", "in", low_ids)])

    def _compute_transaction_count(self):
        Transaction = self.env["fleetone.inventory.transaction"]
        for rec in self:
            rec.transaction_count = Transaction.search_count([
                ("part_id", "=", rec.part_id.id),
                "|", ("location_from_id", "=", rec.location_id.id), ("location_to_id", "=", rec.location_id.id),
            ])

    @api.model
    def _cron_low_stock_activities(self):
        todo = self.env.ref("mail.mail_activity_data_todo", raise_if_not_found=False)
        if not todo:
            return True
        model_id = self.env["ir.model"]._get_id(self._name)
        for rec in self.search([("active", "=", True), ("low_level", ">", 0)]):
            if not rec.is_low_stock or not rec.company_id.fleetone_inventory_enable_low_stock_activity:
                continue
            user = rec.company_id.fleetone_inventory_low_stock_user_id
            if not user:
                continue
            summary = _("FleetOne Low Stock: %s") % rec.part_id.display_name
            existing = self.env["mail.activity"].search([
                ("res_model_id", "=", model_id),
                ("res_id", "=", rec.id),
                ("activity_type_id", "=", todo.id),
                ("user_id", "=", user.id),
                ("summary", "=", summary),
            ], limit=1)
            if not existing:
                rec.activity_schedule(
                    "mail.mail_activity_data_todo",
                    user_id=user.id,
                    summary=summary,
                    note=_("On hand: %(on_hand)s; low level: %(low)s; suggested reorder: %(suggested)s.") % {
                        "on_hand": rec.quantity_on_hand,
                        "low": rec.low_level,
                        "suggested": rec.suggested_order_qty,
                    },
                )
        return True

    def action_open_record(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "res_model": self._name, "res_id": self.id, "view_mode": "form"}

    def action_view_part(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "res_model": "fleetone.part", "res_id": self.part_id.id, "view_mode": "form"}

    def action_view_quants(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Stock Quants"), "res_model": "stock.quant", "view_mode": "list,form",
            "domain": [("product_id", "=", self.product_id.id), ("location_id", "child_of", self.location_id.id)],
        }

    def action_view_moves(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Stock Moves"), "res_model": "stock.move", "view_mode": "list,form",
            "domain": [("product_id", "=", self.product_id.id), "|", ("location_id", "child_of", self.location_id.id), ("location_dest_id", "child_of", self.location_id.id)],
        }

    def action_view_reordering_rules(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Odoo Reordering Rules"), "res_model": "stock.warehouse.orderpoint", "view_mode": "list,form",
            "domain": [("product_id", "=", self.product_id.id), ("location_id", "child_of", self.location_id.id)],
            "context": {"default_product_id": self.product_id.id, "default_location_id": self.location_id.id},
        }

    def action_view_transactions(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Inventory Transactions"), "res_model": "fleetone.inventory.transaction", "view_mode": "list,form",
            "domain": [("part_id", "=", self.part_id.id), "|", ("location_from_id", "=", self.location_id.id), ("location_to_id", "=", self.location_id.id)],
        }

