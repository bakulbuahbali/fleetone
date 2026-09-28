
# -*- coding: utf-8 -*-
"""FleetOne Part semantics on standard Odoo Purchase Order lines."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import _PURCHASE_INTERNAL_WRITE_TOKEN, _PURCHASE_SHORT_CLOSE_TOKEN


class PurchaseOrderLine(models.Model):
    _inherit = "purchase.order.line"

    fleetone_part_id = fields.Many2one(
        "fleetone.part",
        string="FleetOne Part",
        ondelete="restrict",
        check_company=True,
        index=True,
        domain="[('company_id', '=', company_id), ('state', '=', 'active')]",
    )
    fleetone_short_closed_qty = fields.Float(
        string="Closed Remaining Qty",
        digits="Product Unit",
        default=0.0,
        readonly=True,
        copy=False,
        help="Unreceived balance explicitly closed by a FleetOne Purchase Manager without changing issued ordered quantity.",
    )
    fleetone_remaining_qty = fields.Float(
        string="FleetOne Open Qty",
        digits="Product Unit",
        compute="_compute_fleetone_remaining_qty",
        store=True,
    )
    fleetone_inventory_master_id = fields.Many2one(
        "fleetone.inventory.master",
        string="Receipt Inventory Profile",
        compute="_compute_fleetone_inventory_master",
        store=False,
    )
    fleetone_vendor_id = fields.Many2one(
        "fleetone.vendor",
        related="order_id.fleetone_vendor_id",
        string="FleetOne Vendor",
        store=True,
        readonly=True,
        index=True,
    )
    fleetone_receipt_location_id = fields.Many2one(
        "stock.location",
        related="order_id.fleetone_receipt_location_id",
        string="Receipt Location",
        store=True,
        readonly=True,
        index=True,
    )
    fleetone_vehicle_id = fields.Many2one(
        "fleet.vehicle",
        related="order_id.fleetone_vehicle_id",
        string="Unit / Vehicle",
        store=True,
        readonly=True,
        index=True,
    )
    fleetone_purchase_lifecycle_state = fields.Selection(
        related="order_id.fleetone_lifecycle_state",
        string="FleetOne PO Status",
        store=True,
        readonly=True,
        index=True,
    )

    _fleetone_short_closed_nonnegative = models.Constraint(
        "CHECK(fleetone_short_closed_qty >= 0)",
        "FleetOne closed remaining quantity cannot be negative.",
    )

    @api.depends("product_qty", "qty_received", "fleetone_short_closed_qty")
    def _compute_fleetone_remaining_qty(self):
        for line in self:
            line.fleetone_remaining_qty = max(
                line.product_qty - line.qty_received - line.fleetone_short_closed_qty,
                0.0,
            )

    def _compute_fleetone_inventory_master(self):
        Master = self.env["fleetone.inventory.master"]
        for line in self:
            order = line.order_id
            if line.fleetone_part_id and order.fleetone_receipt_location_id:
                line.fleetone_inventory_master_id = Master.search(
                    [
                        ("part_id", "=", line.fleetone_part_id.id),
                        ("location_id", "=", order.fleetone_receipt_location_id.id),
                    ],
                    limit=1,
                )
            else:
                line.fleetone_inventory_master_id = False

    @api.onchange("fleetone_part_id")
    def _onchange_fleetone_part_id(self):
        for line in self:
            if not line.fleetone_part_id:
                continue
            part = line.fleetone_part_id
            line.product_id = part.product_id
            line.product_uom_id = part.uom_id
            if line.order_id.fleetone_vendor_id.purchase_tax_id:
                line.tax_ids = line.order_id.fleetone_vendor_id.purchase_tax_id

    @api.onchange("product_id")
    def _onchange_product_id_fleetone_part(self):
        for line in self:
            if (
                line.order_id.fleetone_purchase_managed
                and line.product_id
                and not line.fleetone_part_id
            ):
                line.fleetone_part_id = self.env["fleetone.part"].search(
                    [
                        ("company_id", "=", line.order_id.company_id.id),
                        ("product_id", "=", line.product_id.id),
                    ],
                    limit=1,
                )

    @api.model_create_multi
    def create(self, vals_list):
        trusted = (
            self.env.context.get("_fleetone_purchase_internal_write_token")
            is _PURCHASE_INTERNAL_WRITE_TOKEN
        )
        for vals in vals_list:
            order = self.env["purchase.order"].browse(vals.get("order_id")).exists()
            if order and order.fleetone_purchase_managed and not trusted:
                order._require_fleetone_purchase_user()
                if order.state == "purchase":
                    raise AccessError(_("Lines cannot be added to an issued FleetOne Purchase Order."))
        lines = super().create(vals_list)
        for line in lines.filtered(lambda row: row.order_id.fleetone_purchase_managed and not row.display_type):
            if line.fleetone_part_id:
                line._check_fleetone_line_contract()
        return lines

    def write(self, vals):
        trusted = (
            self.env.context.get("_fleetone_purchase_internal_write_token")
            is _PURCHASE_INTERNAL_WRITE_TOKEN
        )
        short_close_trusted = (
            self.env.context.get("_fleetone_purchase_short_close_token")
            is _PURCHASE_SHORT_CLOSE_TOKEN
        )
        managed = self.filtered(lambda line: line.order_id.fleetone_purchase_managed)
        if managed and not trusted:
            if "fleetone_short_closed_qty" in vals and not short_close_trusted:
                managed.mapped("order_id")._require_fleetone_purchase_manager()
                raise AccessError(_("Closed remaining quantity is controlled by the FleetOne manager workflow."))
            protected = {
                "order_id",
                "display_type",
                "product_id",
                "fleetone_part_id",
                "product_qty",
                "product_uom_id",
                "price_unit",
                "discount",
                "tax_ids",
                "date_planned",
                "name",
            }
            if protected.intersection(vals):
                managed.mapped("order_id")._require_fleetone_purchase_user()
                issued = managed.filtered(lambda line: line.order_id.state == "purchase")
                if issued:
                    raise AccessError(
                        _("Issued FleetOne PO lines are immutable. Change actual quantity/cost on the receipt.")
                    )
        result = super().write(vals)
        if not trusted:
            for line in self.filtered(
                lambda row: row.order_id.fleetone_purchase_managed
                and not row.display_type
                and row.fleetone_part_id
            ):
                line._check_fleetone_line_contract()
        return result

    def unlink(self):
        managed = self.filtered(lambda line: line.order_id.fleetone_purchase_managed)
        if managed:
            managed.mapped("order_id")._require_fleetone_purchase_user()
        issued = managed.filtered(lambda line: line.order_id.state == "purchase")
        if issued:
            raise AccessError(_("Issued FleetOne PO lines cannot be deleted."))
        return super().unlink()

    def _check_fleetone_line_contract(self):
        self.ensure_one()
        if not self.order_id.fleetone_purchase_managed or self.display_type:
            return True
        part = self.fleetone_part_id
        if not part:
            raise ValidationError(_("Every FleetOne Purchase line must reference a FleetOne Part."))
        if part.state != "active":
            raise ValidationError(_("Only Active FleetOne Parts can be purchased."))
        if part.company_id != self.order_id.company_id:
            raise ValidationError(_("FleetOne Part and Purchase Order must belong to the same company."))
        if self.product_id != part.product_id:
            raise ValidationError(_("Odoo Product must match the selected FleetOne Part."))
        if self.product_qty <= 0:
            raise ValidationError(_("Purchase quantity must be greater than zero."))
        if self.product_uom_id != part.uom_id:
            raise ValidationError(
                _(
                    "FleetOne Purchase uses the Part base UoM to keep receipt and weighted-average-cost "
                    "evidence unambiguous."
                )
            )
        if self.fleetone_short_closed_qty > self.product_qty:
            raise ValidationError(_("Closed remaining quantity cannot exceed ordered quantity."))
        return True

    def action_open_fleetone_part(self):
        self.ensure_one()
        if not self.fleetone_part_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Part"),
            "res_model": "fleetone.part",
            "res_id": self.fleetone_part_id.id,
            "view_mode": "form",
        }

    def action_open_fleetone_inventory_profile(self):
        self.ensure_one()
        if not self.fleetone_inventory_master_id:
            raise UserError(_("No Inventory Master profile exists yet for this Part/location."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Inventory Master"),
            "res_model": "fleetone.inventory.master",
            "res_id": self.fleetone_inventory_master_id.id,
            "view_mode": "form",
        }

    def action_open_fleetone_vendor_price(self):
        self.ensure_one()
        if not self.product_id or not self.order_id.partner_id:
            return False
        seller = self.env["product.supplierinfo"].search(
            [
                ("partner_id", "=", self.order_id.partner_id.id),
                "|",
                ("product_id", "=", self.product_id.id),
                ("product_tmpl_id", "=", self.product_id.product_tmpl_id.id),
            ],
            order="min_qty desc, id",
            limit=1,
        )
        if not seller:
            raise UserError(_("No Odoo vendor price is configured for this Part and vendor."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Vendor Price"),
            "res_model": "product.supplierinfo",
            "res_id": seller.id,
            "view_mode": "form",
        }

