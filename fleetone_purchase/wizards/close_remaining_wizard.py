
# -*- coding: utf-8 -*-
"""Manager confirmation for closing unreceived PO balance."""

from odoo import fields, models, _
from odoo.exceptions import ValidationError


class FleetOnePurchaseCloseRemainingWizard(models.TransientModel):
    _name = "fleetone.purchase.close.remaining.wizard"
    _description = "FleetOne Close Remaining PO Quantity"

    purchase_order_id = fields.Many2one(
        "purchase.order",
        string="Purchase Order",
        required=True,
        readonly=True,
    )
    open_quantity = fields.Float(
        related="purchase_order_id.fleetone_total_open_qty",
        string="Open Quantity",
        readonly=True,
        digits="Product Unit",
    )
    reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one()
        if not self.reason or not self.reason.strip():
            raise ValidationError(_("Enter the business reason for closing the remaining quantity."))
        self.purchase_order_id._fleetone_close_remaining(self.reason)
        return {"type": "ir.actions.act_window_close"}

