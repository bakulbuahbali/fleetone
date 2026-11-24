


# -*- coding: utf-8 -*-
"""FleetWise Update Tank adapted as controlled Odoo Stock receipt + WAC evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from odoo.addons.fleetone_inventory.models.common import _LEDGER_CREATE_TOKEN
from odoo.addons.fleetone_inventory.models.inventory_master import _INVENTORY_MASTER_OWNER_TOKEN

from .common import _FUEL_STOCK_LINK_TOKEN, _FUEL_TANK_RECEIPT_TOKEN


class FleetOneFuelTankReceipt(models.Model):
    _name = "fleetone.fuel.tank.receipt"
    _description = "FleetOne Fuel Tank Receipt / Update Tank"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "receipt_date desc, id desc"

    name = fields.Char(required=True, default="New", copy=False, readonly=True, index=True, tracking=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True, tracking=True)
    state = fields.Selection([
        ("draft", "Draft"), ("waiting_stock", "Waiting Stock"), ("posted", "Posted"), ("cancelled", "Cancelled")
    ], required=True, default="draft", copy=False, tracking=True, index=True)
    receipt_date = fields.Datetime(required=True, default=fields.Datetime.now, index=True, tracking=True)
    tank_id = fields.Many2one("fleetone.fuel.tank", required=True, ondelete="restrict", tracking=True, index=True, domain="[('company_id', '=', company_id), ('state', '=', 'active')]")
    fuel_type_id = fields.Many2one("fleetone.fuel.type", related="tank_id.fuel_type_id", store=True, readonly=True)
    part_id = fields.Many2one("fleetone.part", related="tank_id.part_id", store=True, readonly=True)
    uom_id = fields.Many2one("uom.uom", related="tank_id.uom_id", store=True, readonly=True)
    vendor_id = fields.Many2one("fleetone.vendor", required=True, ondelete="restrict", tracking=True, check_company=True, domain="[('company_id', '=', company_id), ('active', '=', True)]")
    quantity = fields.Float(required=True, digits="Product Unit", tracking=True)
    purchase_unit_cost = fields.Float(required=True, digits="Product Price", tracking=True)
    currency_id = fields.Many2one("res.currency", related="company_id.currency_id", store=True, readonly=True)
    purchase_value = fields.Monetary(compute="_compute_purchase_value", store=True, currency_field="currency_id")
    quantity_before = fields.Float(digits="Product Unit", readonly=True, copy=False)
    quantity_after = fields.Float(digits="Product Unit", readonly=True, copy=False)
    average_cost_before = fields.Float(digits="Product Price", readonly=True, copy=False)
    average_cost_after = fields.Float(digits="Product Price", readonly=True, copy=False)
    inventory_master_id = fields.Many2one("fleetone.inventory.master", readonly=True, copy=False, ondelete="restrict")
    supplier_location_id = fields.Many2one("stock.location", readonly=True, copy=False, ondelete="restrict")
    picking_id = fields.Many2one("stock.picking", string="Odoo Tank Receipt", readonly=True, copy=False, ondelete="restrict")
    stock_move_id = fields.Many2one("stock.move", readonly=True, copy=False, ondelete="restrict")
    external_reference = fields.Char(index=True, tracking=True)
    posted_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    posted_at = fields.Datetime(readonly=True, copy=False)
    notes = fields.Text(tracking=True)

    _quantity_positive = models.Constraint("CHECK(quantity > 0)", "Tank receipt quantity must be greater than zero.")
    _cost_nonnegative = models.Constraint("CHECK(purchase_unit_cost >= 0)", "Tank receipt purchase unit cost cannot be negative.")

    @api.depends("quantity", "purchase_unit_cost")
    def _compute_purchase_value(self):
        for rec in self:
            rec.purchase_value = rec.quantity * rec.purchase_unit_cost

    @api.model_create_multi
    def create(self, vals_list):
        trusted = self.env.context.get("_fleetone_fuel_tank_receipt_token") is _FUEL_TANK_RECEIPT_TOKEN
        protected = {"state", "quantity_before", "quantity_after", "average_cost_before", "average_cost_after", "inventory_master_id", "supplier_location_id", "picking_id", "stock_move_id", "posted_by_id", "posted_at"}
        for vals in vals_list:
            if not trusted and protected.intersection(vals):
                raise AccessError(_("Tank receipt posting evidence cannot be supplied directly."))
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.fuel.tank.receipt") or "New"
        return super().create(vals_list)

    def write(self, vals):
        trusted = self.env.context.get("_fleetone_fuel_tank_receipt_token") is _FUEL_TANK_RECEIPT_TOKEN
        protected = {"state", "quantity_before", "quantity_after", "average_cost_before", "average_cost_after", "inventory_master_id", "supplier_location_id", "picking_id", "stock_move_id", "posted_by_id", "posted_at"}
        if protected.intersection(vals) and not trusted:
            raise AccessError(_("Tank receipt workflow evidence is controlled by Update Tank."))
        if not trusted:
            business_inputs = {"company_id", "receipt_date", "tank_id", "vendor_id", "quantity", "purchase_unit_cost", "external_reference"}
            if self.filtered(lambda r: r.state != "draft") and business_inputs.intersection(vals):
                raise AccessError(_("Tank Receipt business inputs are frozen once stock processing begins."))
            if self.filtered(lambda r: r.state == "posted") and set(vals) - {"notes"}:
                raise AccessError(_("Posted Tank Receipts are immutable evidence."))
        return super().write(vals)

    def unlink(self):
        if self.filtered(lambda r: r.state != "draft"):
            raise AccessError(_("Only Draft Tank Receipts may be deleted."))
        return super().unlink()

    def _internal_write(self, vals):
        return self.with_context(_fleetone_fuel_tank_receipt_token=_FUEL_TANK_RECEIPT_TOKEN).write(vals)

    @api.constrains("company_id", "tank_id", "vendor_id")
    def _check_scope(self):
        for rec in self:
            if rec.tank_id.company_id != rec.company_id:
                raise ValidationError(_("Fuel Tank and Tank Receipt must belong to the same company."))
            if rec.vendor_id.company_id != rec.company_id:
                raise ValidationError(_("Fuel Vendor must belong to the Tank Receipt company."))
            if not rec.vendor_id.partner_id.fleetone_is_fuel_vendor:
                raise ValidationError(_("Vendor Contact must be marked as Fuel / Fluid Vendor."))

    def _require_manager(self):
        if not self.env.user.has_group("fleetone_fuel.group_fleetone_fuel_manager"):
            raise AccessError(_("FleetOne Fuel Manager access is required for Update Tank."))

    def _warehouse(self):
        self.ensure_one()
        return self.tank_id.stock_location_id.warehouse_id or self.company_id.fleetone_inventory_default_warehouse_id or self.env["stock.warehouse"].search([("company_id", "=", self.company_id.id)], limit=1)

    def action_post(self):
        self._require_manager()
        for rec in self:
            if rec.state == "posted":
                continue
            if rec.state == "waiting_stock":
                if not rec.picking_id or rec.picking_id.state != "done":
                    raise UserError(_("The linked Tank Receipt Picking is not Done."))
                rec._finalize_posting(); continue
            if rec.state != "draft":
                raise UserError(_("Only Draft Tank Receipts can be posted."))
            if rec.tank_id.state != "active":
                raise ValidationError(_("Update Tank requires an Active Fuel Tank."))
            profile = self.env["fleetone.inventory.master"].get_or_create_controlled_profile(
                rec.tank_id.part_id, rec.tank_id.stock_location_id, preferred_vendor=rec.vendor_id,
                token=_INVENTORY_MASTER_OWNER_TOKEN,
            )
            warehouse = rec._warehouse()
            if not warehouse:
                raise ValidationError(_("No Odoo Warehouse is available for the Tank company."))
            supplier = warehouse.in_type_id.default_location_src_id
            if not supplier or supplier.usage == "internal":
                supplier = self.env.ref("stock.stock_location_suppliers", raise_if_not_found=False)
            if not supplier:
                raise ValidationError(_("No supplier Stock Location is available for Update Tank."))
            before_qty = profile.quantity_on_hand
            before_cost = profile.average_cost
            denominator = before_qty + rec.quantity
            after_cost = ((before_qty * before_cost) + (rec.quantity * rec.purchase_unit_cost)) / denominator if denominator > 0 else rec.purchase_unit_cost
            picking = self.env["stock.picking"].with_context(_fleetone_fuel_stock_link_token=_FUEL_STOCK_LINK_TOKEN).create({
                "picking_type_id": warehouse.in_type_id.id, "location_id": supplier.id, "location_dest_id": rec.tank_id.stock_location_id.id,
                "origin": rec.name, "fleetone_fuel_tank_receipt_id": rec.id, "fleetone_fuel_flow": "tank_receipt",
            })
            move = self.env["stock.move"].with_context(_fleetone_fuel_stock_link_token=_FUEL_STOCK_LINK_TOKEN).create({
                "name": _("Update Tank %s") % rec.tank_id.display_name, "product_id": rec.part_id.product_id.id,
                "product_uom_qty": rec.quantity, "product_uom": rec.uom_id.id, "price_unit": rec.purchase_unit_cost,
                "picking_id": picking.id, "location_id": supplier.id, "location_dest_id": rec.tank_id.stock_location_id.id,
                "fleetone_part_id": rec.part_id.id, "fleetone_fuel_tank_receipt_id": rec.id, "fleetone_fuel_flow": "tank_receipt",
            })
            rec._internal_write({
                "inventory_master_id": profile.id, "supplier_location_id": supplier.id, "quantity_before": before_qty,
                "average_cost_before": before_cost, "average_cost_after": after_cost, "picking_id": picking.id, "stock_move_id": move.id,
            })
            result = picking.button_validate()
            if isinstance(result, dict) or picking.state != "done":
                rec._internal_write({"state": "waiting_stock"})
                return result if isinstance(result, dict) else rec.action_open_picking()
            rec._finalize_posting()
        return True

    def action_sync_stock_result(self):
        self._require_manager()
        for rec in self:
            if rec.state != "waiting_stock" or not rec.picking_id or rec.picking_id.state != "done":
                raise UserError(_("Tank Receipt is not waiting on a Done Odoo Stock Picking."))
            rec._finalize_posting()
        return True

    def _finalize_posting(self):
        self.ensure_one()
        profile = self.inventory_master_id
        after_qty = profile.quantity_on_hand
        profile.apply_controlled_average_cost(self.average_cost_after, after_qty, token=_INVENTORY_MASTER_OWNER_TOKEN)
        self.env["fleetone.inventory.transaction"].create_from_owner({
            "company_id": self.company_id.id, "transaction_date": fields.Datetime.now(), "transaction_type": "fuel",
            "part_id": self.part_id.id, "location_from_id": self.supplier_location_id.id, "location_to_id": self.tank_id.stock_location_id.id,
            "quantity": self.quantity, "quantity_before": self.quantity_before, "quantity_after": after_qty,
            "unit_cost": self.purchase_unit_cost, "cost_before": self.average_cost_before, "cost_after": self.average_cost_after,
            "vendor_id": self.vendor_id.id, "picking_id": self.picking_id.id, "stock_move_id": self.stock_move_id.id,
            "source_model": self._name, "source_res_id": self.id, "source_reference": self.name,
            "note": _("FleetWise Update Tank receipt for %s") % self.tank_id.display_name,
        }, _LEDGER_CREATE_TOKEN)
        self._internal_write({"quantity_after": after_qty, "state": "posted", "posted_by_id": self.env.user.id, "posted_at": fields.Datetime.now()})
        return True

    def action_cancel(self):
        self._require_manager()
        if self.filtered(lambda r: r.state not in {"draft", "waiting_stock"}):
            raise UserError(_("Only Draft/Waiting Stock Tank Receipts can be cancelled."))
        for rec in self:
            if rec.picking_id and rec.picking_id.state not in {"draft", "cancel"}:
                raise UserError(_("Cancel the linked Odoo Tank Receipt Picking before cancelling this evidence."))
        self._internal_write({"state": "cancelled"}); return True

    def action_open_tank(self):
        self.ensure_one(); return {"type": "ir.actions.act_window", "res_model": "fleetone.fuel.tank", "res_id": self.tank_id.id, "view_mode": "form"}
    def action_open_picking(self):
        self.ensure_one(); return {"type": "ir.actions.act_window", "res_model": "stock.picking", "res_id": self.picking_id.id, "view_mode": "form"} if self.picking_id else False
    def action_view_inventory_transactions(self):
        self.ensure_one(); return {"type": "ir.actions.act_window", "res_model": "fleetone.inventory.transaction", "view_mode": "list,form", "domain": [("source_model", "=", self._name), ("source_res_id", "=", self.id)]}
