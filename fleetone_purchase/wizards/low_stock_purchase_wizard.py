
# -*- coding: utf-8 -*-
"""FleetWise Automated PO / Quick Receipt wizard driven by Inventory Master low stock."""

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

from odoo.addons.fleetone_purchase.models.common import require_purchase_user


class FleetOnePurchaseLowStockWizard(models.TransientModel):
    _name = "fleetone.purchase.low.stock.wizard"
    _description = "FleetOne Automated PO from Low Stock"

    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
    )
    location_id = fields.Many2one(
        "stock.location",
        string="Inventory Location",
        required=True,
        domain="[('usage', '=', 'internal'), ('fleetone_inventory_enabled', '=', True)]",
    )
    vendor_id = fields.Many2one(
        "fleetone.vendor",
        string="Parts Supplier",
        required=True,
        domain="[('company_id', '=', company_id), ('active', '=', True), ('is_parts_supplier', '=', True)]",
    )
    line_ids = fields.One2many(
        "fleetone.purchase.low.stock.wizard.line",
        "wizard_id",
        string="Low Stock Parts",
    )
    loaded = fields.Boolean(readonly=True)
    selected_count = fields.Integer(compute="_compute_totals")
    estimated_total = fields.Monetary(
        compute="_compute_totals",
        currency_field="currency_id",
        string="Estimated Total",
    )
    currency_id = fields.Many2one("res.currency", related="company_id.currency_id")

    @api.model
    def default_get(self, field_names):
        values = super().default_get(field_names)
        company = self.env.company
        if "location_id" in field_names and company.fleetone_purchase_default_location_id:
            values["location_id"] = company.fleetone_purchase_default_location_id.id
        return values

    @api.depends("line_ids.selected", "line_ids.order_qty", "line_ids.estimated_unit_cost")
    def _compute_totals(self):
        for wizard in self:
            selected = wizard.line_ids.filtered("selected")
            wizard.selected_count = len(selected)
            wizard.estimated_total = sum(selected.mapped("estimated_subtotal"))

    @api.onchange("company_id")
    def _onchange_company_id(self):
        for wizard in self:
            wizard.location_id = wizard.company_id.fleetone_purchase_default_location_id
            wizard.vendor_id = False
            wizard.line_ids = [(5, 0, 0)]
            wizard.loaded = False

    @api.onchange("location_id", "vendor_id")
    def _onchange_scope(self):
        for wizard in self:
            wizard.line_ids = [(5, 0, 0)]
            wizard.loaded = False

    def _validate_scope(self):
        self.ensure_one()
        require_purchase_user(self.env)
        if self.company_id not in self.env.user.company_ids:
            raise ValidationError(_("The selected company is not allowed for your user."))
        if (
            not self.location_id
            or not self.location_id.active
            or self.location_id.usage != "internal"
            or not self.location_id.fleetone_inventory_enabled
        ):
            raise ValidationError(_("Select an enabled FleetOne internal Inventory Location."))
        if self.location_id.company_id and self.location_id.company_id != self.company_id:
            raise ValidationError(_("Inventory Location and company do not match."))
        if (
            not self.vendor_id
            or not self.vendor_id.active
            or not self.vendor_id.is_parts_supplier
            or self.vendor_id.company_id != self.company_id
        ):
            raise ValidationError(_("Select an active Parts Supplier for the selected company."))
        return True

    def _estimate_company_unit_cost(self, profile, quantity):
        self.ensure_one()
        product = profile.part_id.product_id
        seller = product._select_seller(
            partner_id=self.vendor_id.partner_id,
            quantity=quantity,
            date=fields.Date.context_today(self),
            uom_id=profile.part_id.uom_id,
        )
        if not seller:
            return max(profile.average_cost, 0.0)
        seller_currency = seller.currency_id or self.company_id.currency_id
        return seller_currency._convert(
            # Supplierinfo remains Odoo's vendor-price authority.  In Odoo 19
            # price_discounted already applies the supplier discount and UoM
            # normalization, so automated reorder estimates use the same net
            # commercial basis as an RFQ line.
            seller.price_discounted,
            self.company_id.currency_id,
            self.company_id,
            fields.Date.context_today(self),
        )

    def action_load_low_stock(self):
        self.ensure_one()
        self._validate_scope()
        Master = self.env["fleetone.inventory.master"]
        profiles = Master.search(
            [
                ("company_id", "=", self.company_id.id),
                ("location_id", "=", self.location_id.id),
                ("active", "=", True),
                ("is_low_stock", "=", True),
                ("part_id.state", "=", "active"),
            ],
            order="part_id",
        )
        commands = [(5, 0, 0)]
        for profile in profiles:
            if self.company_id.fleetone_purchase_reorder_to_high:
                suggested = profile.suggested_order_qty
                if suggested <= 0:
                    suggested = max(
                        profile.high_level - profile.quantity_on_hand,
                        profile.minimum_order_qty,
                        0.0,
                    )
            else:
                suggested = max(
                    profile.low_level - profile.quantity_on_hand,
                    profile.minimum_order_qty,
                    0.0,
                )
            if suggested <= 0:
                continue
            commands.append(
                (
                    0,
                    0,
                    {
                        "inventory_master_id": profile.id,
                        "selected": True,
                        "order_qty": suggested,
                        "estimated_unit_cost": self._estimate_company_unit_cost(
                            profile, suggested
                        ),
                    },
                )
            )
        self.line_ids = commands
        self.loaded = True
        if not self.line_ids:
            return {
                "type": "ir.actions.client",
                "tag": "display_notification",
                "params": {
                    "title": _("Automated PO"),
                    "message": _("No low-stock FleetOne Parts were found for this location."),
                    "type": "info",
                    "sticky": False,
                },
            }
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Automated PO"),
                "message": _("%s low-stock Parts loaded.") % len(self.line_ids),
                "type": "success",
                "sticky": False,
            },
        }

    def _selected_lines(self):
        self.ensure_one()
        self._validate_scope()
        if not self.loaded:
            raise UserError(_("Load Low Stock Parts first."))
        lines = self.line_ids.filtered("selected")
        if not lines:
            raise ValidationError(_("Select at least one low-stock Part."))
        if any(line.order_qty <= 0 for line in lines):
            raise ValidationError(_("Every selected Part must have an Order Quantity greater than zero."))
        return lines

    def action_create_purchase_order(self):
        self.ensure_one()
        lines = self._selected_lines()
        # Build all PO lines in the same create call. This preserves the
        # fail-closed FleetOne rule that a managed PO cannot exist without Parts.
        po_currency = self.vendor_id.currency_id or self.company_id.currency_id
        line_commands = []
        for row in lines:
            part = row.part_id
            price_po_currency = self.company_id.currency_id._convert(
                row.estimated_unit_cost,
                po_currency,
                self.company_id,
                fields.Date.context_today(self),
            )
            line_commands.append(
                (
                    0,
                    0,
                    {
                        "fleetone_part_id": part.id,
                        "product_id": part.product_id.id,
                        "product_qty": row.order_qty,
                        "product_uom_id": part.uom_id.id,
                        "price_unit": price_po_currency,
                        "date_planned": fields.Datetime.now(),
                        "name": part.name or part.product_id.display_name,
                        "tax_ids": [(6, 0, self.vendor_id.purchase_tax_id.ids)],
                    },
                )
            )

        order = self.env["purchase.order"].with_context(fleetone_purchase_entry=True).create(
            {
                "fleetone_purchase_managed": True,
                "fleetone_vendor_id": self.vendor_id.id,
                "partner_id": self.vendor_id.partner_id.id,
                "fleetone_receipt_location_id": self.location_id.id,
                "fleetone_purchase_source": "low_stock",
                "payment_term_id": self.vendor_id.account_payment_term_id.id or False,
                "currency_id": po_currency.id,
                "fleetone_tax_rate_snapshot": self.vendor_id.tax_rate or 0.0,
                "origin": _("FleetOne Automated PO - %s") % self.location_id.display_name,
                "order_line": line_commands,
            }
        )
        order._check_fleetone_purchase_contract()
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Purchase Order"),
            "res_model": "purchase.order",
            "res_id": order.id,
            "view_mode": "form",
            "views": [(self.env.ref("fleetone_purchase.view_fleetone_purchase_order_form").id, "form")],
        }

    def action_create_quick_receipt(self):
        self.ensure_one()
        lines = self._selected_lines()
        receipt = self.env["fleetone.inventory.quick.receive"].create(
            {
                "vendor_id": self.vendor_id.id,
                "location_dest_id": self.location_id.id,
                "freight_amount": 0.0,
                "tax_rate": self.vendor_id.tax_rate or 0.0,
                "note": _("Created from FleetOne Automated PO low-stock review."),
                "line_ids": [
                    (
                        0,
                        0,
                        {
                            "part_id": row.part_id.id,
                            "quantity": row.order_qty,
                            "unit_cost": row.estimated_unit_cost,
                        },
                    )
                    for row in lines
                ],
            }
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Quick Receive"),
            "res_model": "fleetone.inventory.quick.receive",
            "res_id": receipt.id,
            "view_mode": "form",
        }

    def action_print_low_stock(self):
        self.ensure_one()
        self._selected_lines()
        return self.env.ref("fleetone_purchase.action_report_fleetone_low_stock_review").report_action(self)

    def action_preview_low_stock(self):
        self.ensure_one()
        self._validate_scope()
        return {
            "type": "ir.actions.act_window",
            "name": _("Low Stock Inventory"),
            "res_model": "fleetone.inventory.master",
            "view_mode": "list,form",
            "domain": [
                ("company_id", "=", self.company_id.id),
                ("location_id", "=", self.location_id.id),
                ("active", "=", True),
                ("is_low_stock", "=", True),
            ],
        }


class FleetOnePurchaseLowStockWizardLine(models.TransientModel):
    _name = "fleetone.purchase.low.stock.wizard.line"
    _description = "FleetOne Automated PO Low Stock Line"
    _order = "part_id"

    wizard_id = fields.Many2one(
        "fleetone.purchase.low.stock.wizard",
        required=True,
        ondelete="cascade",
    )
    company_id = fields.Many2one(related="wizard_id.company_id")
    currency_id = fields.Many2one(related="wizard_id.currency_id")
    inventory_master_id = fields.Many2one(
        "fleetone.inventory.master",
        required=True,
        readonly=True,
    )
    part_id = fields.Many2one(
        "fleetone.part",
        related="inventory_master_id.part_id",
        readonly=True,
    )
    selected = fields.Boolean(default=True)
    quantity_on_hand = fields.Float(
        related="inventory_master_id.quantity_on_hand",
        digits="Product Unit",
        readonly=True,
    )
    low_level = fields.Float(
        related="inventory_master_id.low_level",
        digits="Product Unit",
        readonly=True,
    )
    high_level = fields.Float(
        related="inventory_master_id.high_level",
        digits="Product Unit",
        readonly=True,
    )
    suggested_qty = fields.Float(
        related="inventory_master_id.suggested_order_qty",
        digits="Product Unit",
        readonly=True,
    )
    order_qty = fields.Float(string="Order Qty", digits="Product Unit", required=True)
    estimated_unit_cost = fields.Monetary(
        string="Estimated Unit Cost",
        currency_field="currency_id",
        required=True,
    )
    estimated_subtotal = fields.Monetary(
        compute="_compute_estimated_subtotal",
        currency_field="currency_id",
    )
    preferred_vendor_id = fields.Many2one(
        related="inventory_master_id.preferred_vendor_id",
        readonly=True,
    )

    _positive_order_qty = models.Constraint(
        "CHECK(order_qty > 0)",
        "Automated PO Order Quantity must be greater than zero.",
    )
    _nonnegative_estimated_cost = models.Constraint(
        "CHECK(estimated_unit_cost >= 0)",
        "Automated PO estimated unit cost cannot be negative.",
    )

    @api.depends("order_qty", "estimated_unit_cost")
    def _compute_estimated_subtotal(self):
        for line in self:
            line.estimated_subtotal = line.order_qty * line.estimated_unit_cost

    def action_open_part(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Part"),
            "res_model": "fleetone.part",
            "res_id": self.part_id.id,
            "view_mode": "form",
        }

    def action_open_inventory_master(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Inventory Master"),
            "res_model": "fleetone.inventory.master",
            "res_id": self.inventory_master_id.id,
            "view_mode": "form",
        }

    def action_open_preferred_vendor(self):
        self.ensure_one()
        if not self.preferred_vendor_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Preferred Vendor"),
            "res_model": "fleetone.vendor",
            "res_id": self.preferred_vendor_id.id,
            "view_mode": "form",
        }

