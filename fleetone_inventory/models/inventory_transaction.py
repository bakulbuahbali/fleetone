# -*- coding: utf-8 -*-
"""Immutable FleetOne inventory business ledger.

The ledger supplements, but never replaces, Odoo stock moves/quants/valuation.
Later FleetOne addons can append source-linked evidence through the protected
owner API instead of writing historical rows directly.
"""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

from .common import _LEDGER_CREATE_TOKEN


class FleetOneInventoryTransaction(models.Model):
    _name = "fleetone.inventory.transaction"
    _description = "FleetOne Inventory Transaction"
    _inherit = ["mail.thread"]
    _order = "transaction_date desc, id desc"

    name = fields.Char(required=True, default="New", copy=False, readonly=True, index=True)
    company_id = fields.Many2one("res.company", required=True, index=True, readonly=True)
    transaction_date = fields.Datetime(required=True, default=fields.Datetime.now, index=True, readonly=True)
    transaction_type = fields.Selection(
        [
            ("adjustment", "Adjustment"),
            ("quick_receive", "Quick Receive"),
            ("return", "Vendor Return"),
            ("transfer", "Transfer"),
            ("supplies", "Supplies Issue"),
            ("purchase", "Purchase / PO Receipt"),
            ("repair", "Repair / Work Order"),
            ("other", "Other"),
        ],
        required=True,
        index=True,
        readonly=True,
    )
    part_id = fields.Many2one("fleetone.part", required=True, index=True, readonly=True, ondelete="restrict")
    product_id = fields.Many2one("product.product", related="part_id.product_id", store=True, index=True, readonly=True)
    location_from_id = fields.Many2one("stock.location", index=True, readonly=True, ondelete="restrict")
    location_to_id = fields.Many2one("stock.location", index=True, readonly=True, ondelete="restrict")
    quantity = fields.Float(required=True, digits="Product Unit", readonly=True, help="Signed business quantity: receipt/positive adjustment positive; issue/return negative.")
    quantity_before = fields.Float(digits="Product Unit", readonly=True)
    quantity_after = fields.Float(digits="Product Unit", readonly=True)
    unit_cost = fields.Float(digits="Product Price", readonly=True)
    cost_before = fields.Float(digits="Product Price", readonly=True)
    cost_after = fields.Float(digits="Product Price", readonly=True)
    transaction_value = fields.Monetary(compute="_compute_transaction_value", currency_field="currency_id", store=True, readonly=True)
    currency_id = fields.Many2one("res.currency", related="company_id.currency_id", store=True, readonly=True)
    vendor_id = fields.Many2one("fleetone.vendor", readonly=True, ondelete="restrict")
    vehicle_id = fields.Many2one("fleet.vehicle", readonly=True, ondelete="set null")
    picking_id = fields.Many2one("stock.picking", readonly=True, ondelete="set null")
    stock_move_id = fields.Many2one("stock.move", readonly=True, ondelete="set null")
    source_model = fields.Char(required=True, index=True, readonly=True)
    source_res_id = fields.Integer(required=True, index=True, readonly=True)
    source_reference = fields.Char(index=True, readonly=True)
    note = fields.Text(readonly=True)

    _name_company_unique = models.Constraint(
        "UNIQUE(name, company_id)",
        "Inventory Transaction number must be unique per company.",
    )
    _source_identity_unique = models.Constraint(
        "UNIQUE(source_model, source_res_id, part_id, stock_move_id)",
        "The same source/part/stock-move evidence can only be recorded once.",
    )

    @api.constrains("company_id", "part_id", "vehicle_id", "vendor_id", "stock_move_id", "picking_id", "location_from_id", "location_to_id")
    def _check_evidence_company(self):
        for record in self:
            if record.part_id.company_id != record.company_id:
                raise ValidationError(_("Inventory ledger Part must belong to the ledger company."))
            for linked in (record.vehicle_id, record.vendor_id, record.stock_move_id,
                           record.picking_id, record.location_from_id, record.location_to_id):
                if linked and linked.company_id and linked.company_id != record.company_id:
                    raise ValidationError(_("Inventory ledger evidence must belong to the same company."))
            if record.stock_move_id and record.stock_move_id.product_id != record.product_id:
                raise ValidationError(_("Inventory ledger Stock Move must match its Part product."))
            if record.source_res_id <= 0:
                raise ValidationError(_("Inventory ledger requires a positive source record identity."))

    @api.depends("quantity", "unit_cost")
    def _compute_transaction_value(self):
        for rec in self:
            rec.transaction_value = rec.quantity * rec.unit_cost

    @api.model_create_multi
    def create(self, vals_list):
        if self.env.context.get("_fleetone_inventory_ledger_create_token") is not _LEDGER_CREATE_TOKEN:
            raise AccessError(_("Inventory history can only be created by a controlled FleetOne owner workflow."))
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.inventory.transaction") or "New"
        return super().create(vals_list)

    @api.model
    def create_from_owner(self, vals_list, token):
        """Stable in-process append API for current and later named owners.

        Callers must pass the exact module-private token.  A JSON/RPC client
        cannot manufacture that Python object.
        """
        if token is not _LEDGER_CREATE_TOKEN:
            raise AccessError(_("Invalid inventory ledger owner capability."))
        if isinstance(vals_list, dict):
            vals_list = [vals_list]
        return self.with_context(_fleetone_inventory_ledger_create_token=_LEDGER_CREATE_TOKEN).create(vals_list)

    def write(self, vals):
        raise AccessError(_("Posted FleetOne Inventory Transactions are immutable."))

    def unlink(self):
        raise AccessError(_("Posted FleetOne Inventory Transactions cannot be deleted."))

    def copy(self, default=None):
        raise AccessError(_("Inventory Transactions cannot be duplicated."))

    def action_open_part(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "res_model": "fleetone.part", "res_id": self.part_id.id, "view_mode": "form"}

    def action_open_picking(self):
        self.ensure_one()
        if not self.picking_id:
            return False
        return {"type": "ir.actions.act_window", "res_model": "stock.picking", "res_id": self.picking_id.id, "view_mode": "form"}

    def action_open_stock_move(self):
        self.ensure_one()
        if not self.stock_move_id:
            return False
        return {"type": "ir.actions.act_window", "res_model": "stock.move", "res_id": self.stock_move_id.id, "view_mode": "form"}

