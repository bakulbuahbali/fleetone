
# -*- coding: utf-8 -*-
"""Purchase smart navigation on the existing FleetOne Part master."""

from odoo import fields, models, _


class FleetOnePart(models.Model):
    _inherit = "fleetone.part"

    fleetone_purchase_order_count = fields.Integer(compute="_compute_fleetone_purchase_counts")
    fleetone_supplier_price_count = fields.Integer(compute="_compute_fleetone_purchase_counts")

    def _compute_fleetone_purchase_counts(self):
        PurchaseLine = self.env["purchase.order.line"]
        SupplierInfo = self.env["product.supplierinfo"]
        for part in self:
            part.fleetone_purchase_order_count = PurchaseLine.search_count(
                [
                    ("fleetone_part_id", "=", part.id),
                    ("order_id.fleetone_purchase_managed", "=", True),
                ]
            )
            part.fleetone_supplier_price_count = SupplierInfo.search_count(
                [
                    "|",
                    ("fleetone_part_id", "=", part.id),
                    ("product_tmpl_id", "=", part.product_id.product_tmpl_id.id),
                ]
            )

    def action_view_fleetone_purchase_orders(self):
        self.ensure_one()
        lines = self.env["purchase.order.line"].search(
            [
                ("fleetone_part_id", "=", self.id),
                ("order_id.fleetone_purchase_managed", "=", True),
            ]
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Purchase Orders"),
            "res_model": "purchase.order",
            "view_mode": "list,form",
            "domain": [("id", "in", lines.order_id.ids)],
        }

    def action_view_fleetone_supplier_prices(self):
        self.ensure_one()
        prices = self.env["product.supplierinfo"].search(
            [
                "|",
                ("fleetone_part_id", "=", self.id),
                ("product_tmpl_id", "=", self.product_id.product_tmpl_id.id),
            ]
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Vendor Prices"),
            "res_model": "product.supplierinfo",
            "view_mode": "list,form",
            "domain": [("id", "in", prices.ids)],
        }

