
# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError


class PurchaseOrderLine(models.Model):
    _inherit = "purchase.order.line"

    fleetone_tire_part = fields.Boolean(related="fleetone_part_id.fleetone_is_tire_part", store=True, readonly=True)
    fleetone_tire_count = fields.Integer(compute="_compute_fleetone_tire_count")
    fleetone_tire_available_create_qty = fields.Float(compute="_compute_fleetone_tire_count", digits="Product Unit")

    def _compute_fleetone_tire_count(self):
        Tire = self.env["fleetone.tire"]
        for line in self:
            count = Tire.search_count([("purchase_order_line_id", "=", line.id)])
            line.fleetone_tire_count = count
            line.fleetone_tire_available_create_qty = max(line.qty_received - count, 0.0)

    def _fleetone_tire_received_unit_cost_company(self):
        """Return received Tire unit cost in company currency.

        FleetOne Purchase allows the receiver to correct actual unit cost on
        each incoming Stock Move.  Tire serialization must consume that posted
        receipt evidence rather than copying the original PO catalogue price,
        especially when the PO currency differs from the company currency.
        """
        self.ensure_one()
        receipt_location = self.order_id.fleetone_receipt_location_id
        moves = self.move_ids.filtered(
            lambda move: move.state == "done"
            and move.fleetone_purchase_ledger_finalized
            and (not receipt_location or move.location_dest_id == receipt_location)
            and move.quantity > 0
        )
        received_quantity = sum(moves.mapped("quantity"))
        if received_quantity > 0:
            return sum(
                move.quantity * max(move.fleetone_received_unit_cost_company, 0.0)
                for move in moves
            ) / received_quantity

        # Defensive fallback for historical receipts whose FleetOne move
        # evidence predates the Purchase hardening.  Convert the net PO price
        # into company currency; never mix PO currency into Tire company cost.
        order = self.order_id
        net_unit_cost = max(self.price_unit_discounted, 0.0)
        currency = self.currency_id or order.currency_id
        company_currency = order.company_id.currency_id
        if currency and currency != company_currency:
            net_unit_cost = currency._convert(
                net_unit_cost, company_currency, order.company_id,
                fields.Date.to_date(order.date_order or fields.Datetime.now()),
            )
        return net_unit_cost

    def action_create_fleetone_tires(self):
        self.ensure_one()
        if not self.env.user.has_group("fleetone_tire.group_fleetone_tire_user"):
            raise AccessError(_("FleetOne Tire User access is required."))
        if not self.fleetone_part_id or not self.fleetone_part_id.fleetone_is_tire_part:
            raise UserError(_("Mark the FleetOne Part as a Tire Part before creating serialized Tires."))
        if self.qty_received <= 0:
            raise UserError(_("Tire records can only be created from received Purchase quantities."))
        if self.fleetone_tire_available_create_qty < 1:
            raise UserError(_("All received Tire quantity on this Purchase line is already represented by Tire records."))
        return {
            "type": "ir.actions.act_window", "name": _("Create Tires from Purchase Receipt"),
            "res_model": "fleetone.tire.create.from.purchase.wizard", "view_mode": "form", "target": "new",
            "context": {"default_purchase_line_id": self.id},
        }

    def action_view_fleetone_tires(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Tires from Purchase Line"),
            "res_model": "fleetone.tire", "view_mode": "list,form", "domain": [("purchase_order_line_id", "=", self.id)],
        }


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    fleetone_tire_count = fields.Integer(compute="_compute_fleetone_tire_count")

    def _compute_fleetone_tire_count(self):
        Tire = self.env["fleetone.tire"]
        for order in self:
            order.fleetone_tire_count = Tire.search_count([("purchase_order_line_id.order_id", "=", order.id)])

    def action_view_fleetone_tires(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window", "name": _("Purchased Tires"), "res_model": "fleetone.tire",
            "view_mode": "list,form,kanban", "domain": [("purchase_order_line_id.order_id", "=", self.id)],
        }

