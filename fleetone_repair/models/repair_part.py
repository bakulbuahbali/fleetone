# -*- coding: utf-8 -*-
"""Repair Part line with controlled Odoo Stock issue/return."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import _REPAIR_INTERNAL_TOKEN, require_repair_user

try:
    from odoo.addons.fleetone_inventory.models.common import _LEDGER_CREATE_TOKEN
except Exception:
    _LEDGER_CREATE_TOKEN = None


class FleetOneRepairPart(models.Model):
    _name = "fleetone.repair.part"
    _description = "FleetOne Repair Part"
    _order = "id"

    repair_order_id = fields.Many2one("fleetone.repair.order", required=True, ondelete="cascade", index=True)
    job_id = fields.Many2one("fleetone.repair.job", required=True, ondelete="cascade", domain="[('repair_order_id','=',repair_order_id)]")
    company_id = fields.Many2one(related="repair_order_id.company_id", store=True, readonly=True, index=True)
    vehicle_id = fields.Many2one(related="repair_order_id.vehicle_id", store=True, readonly=True, index=True)
    part_id = fields.Many2one("fleetone.part", required=True, ondelete="restrict", domain="[('state','=','active')]")
    product_id = fields.Many2one(related="part_id.product_id", store=True, readonly=True)
    uom_id = fields.Many2one(related="part_id.uom_id", store=True, readonly=True)
    source_location_id = fields.Many2one(
        "stock.location", ondelete="restrict",
        domain="[('usage','=','internal'),('fleetone_inventory_enabled','=',True)]",
    )
    available_quantity = fields.Float(
        string="Available", compute="_compute_inventory_snapshot", digits="Product Unit"
    )
    inventory_average_cost = fields.Float(
        string="Inventory Avg. Cost", compute="_compute_inventory_snapshot", digits="Product Price"
    )
    quantity = fields.Float(required=True, default=1.0, digits="Product Unit")
    unit_cost = fields.Monetary(currency_field="currency_id", required=True, default=0.0)
    subtotal = fields.Monetary(compute="_compute_subtotal", store=True, currency_field="currency_id")
    currency_id = fields.Many2one(related="repair_order_id.currency_id", store=True, readonly=True)
    from_vendor = fields.Boolean(string="Direct from Vendor")
    vendor_id = fields.Many2one("fleetone.vendor", ondelete="restrict", domain="[('active','=',True),('is_parts_supplier','=',True)]")
    warranty_part = fields.Boolean()
    state = fields.Selection(
        [("draft", "Draft"), ("pending_issue", "Pending Issue"), ("issued", "Issued"), ("pending_return", "Pending Return"), ("returned", "Returned"), ("cancelled", "Cancelled")],
        default="draft", required=True, copy=False, index=True,
    )
    picking_id = fields.Many2one("stock.picking", readonly=True, copy=False, ondelete="restrict")
    stock_move_id = fields.Many2one("stock.move", readonly=True, copy=False, ondelete="restrict")
    note = fields.Text()

    @api.depends("part_id", "source_location_id", "company_id")
    def _compute_inventory_snapshot(self):
        Inventory = self.env["fleetone.inventory.master"]
        for rec in self:
            inventory = Inventory.search([
                ("company_id", "=", rec.company_id.id),
                ("part_id", "=", rec.part_id.id),
                ("location_id", "=", rec.source_location_id.id),
                ("active", "=", True),
            ], limit=1) if rec.company_id and rec.part_id and rec.source_location_id else Inventory.browse()
            rec.available_quantity = inventory.available_quantity if inventory else 0.0
            rec.inventory_average_cost = inventory.average_cost if inventory else 0.0

    @api.onchange("from_vendor")
    def _onchange_from_vendor(self):
        for rec in self:
            if rec.from_vendor:
                rec.source_location_id = False
            elif not rec.source_location_id:
                location = rec.company_id.fleetone_default_inventory_location_id
                if location and location.active and location.usage == "internal" and location.fleetone_inventory_enabled:
                    rec.source_location_id = location

    @api.onchange("part_id", "source_location_id")
    def _onchange_inventory_cost(self):
        for rec in self:
            rec._compute_inventory_snapshot()
            if rec.part_id and rec.source_location_id and not rec.unit_cost:
                rec.unit_cost = rec.inventory_average_cost

    @api.depends("quantity", "unit_cost")
    def _compute_subtotal(self):
        for rec in self:
            rec.subtotal = rec.quantity * rec.unit_cost

    @api.model_create_multi
    def create(self, vals_list):
        require_repair_user(self.env)
        normalized = []
        for source in vals_list:
            vals = dict(source)
            if not vals.get("from_vendor") and not vals.get("source_location_id"):
                order = self.env["fleetone.repair.order"].browse(vals.get("repair_order_id")) if vals.get("repair_order_id") else self.env["fleetone.repair.order"]
                company = order.company_id if order else self.env.company
                location = company.fleetone_default_inventory_location_id
                if location and location.active and location.usage == "internal" and location.fleetone_inventory_enabled:
                    vals["source_location_id"] = location.id
            normalized.append(vals)
        records = super().create(normalized)
        records._validate_part()
        return records

    def write(self, vals):
        internal = self.env.context.get("_fleetone_repair_internal_token") is _REPAIR_INTERNAL_TOKEN
        if not internal:
            require_repair_user(self.env)
            if "state" in vals or {"picking_id", "stock_move_id"}.intersection(vals):
                raise AccessError(_("Part state and Stock evidence are workflow-controlled."))
            if any(rec.state != "draft" for rec in self):
                raise AccessError(_("Non-Draft Repair Part evidence is workflow-controlled and immutable."))
            if any(rec.repair_order_id.state in ("closed", "cancelled") for rec in self):
                raise AccessError(_("Parts on Closed/Cancelled Repair Orders are immutable."))
        result = super().write(vals)
        self._validate_part()
        return result

    def unlink(self):
        require_repair_user(self.env)
        if any(rec.state != "draft" or rec.repair_order_id.state in ("closed", "cancelled") for rec in self):
            raise AccessError(_("Only Draft Part lines on active Repair Orders can be deleted."))
        return super().unlink()

    @api.constrains("part_id", "source_location_id", "quantity", "unit_cost", "job_id", "vendor_id", "from_vendor")
    def _validate_part(self):
        for rec in self:
            if rec.job_id.repair_order_id != rec.repair_order_id:
                raise ValidationError(_("Part Job must belong to the same Repair Order."))
            if rec.part_id.company_id != rec.company_id or rec.part_id.state != "active":
                raise ValidationError(_("Part must be Active and belong to the Repair Order company."))
            if rec.quantity <= 0:
                raise ValidationError(_("Part Quantity must be greater than zero."))
            if rec.unit_cost < 0:
                raise ValidationError(_("Part Unit Cost cannot be negative."))
            if not rec.from_vendor:
                if not rec.source_location_id:
                    raise ValidationError(_("Part Source Location is required for Stock-issued Parts."))
                if not rec.source_location_id.active or rec.source_location_id.usage != "internal":
                    raise ValidationError(_("Part Source Location must be an active internal Stock Location."))
                if rec.source_location_id.company_id and rec.source_location_id.company_id != rec.company_id:
                    raise ValidationError(_("Part Source Location must belong to the Repair Order company."))
                if not rec.source_location_id.fleetone_inventory_enabled:
                    raise ValidationError(_("Enable FleetOne Inventory on the Part Source Location."))
            if rec.from_vendor and not rec.vendor_id:
                raise ValidationError(_("Vendor is required when Direct from Vendor is selected."))
            if rec.vendor_id and (rec.vendor_id.company_id != rec.company_id or not rec.vendor_id.is_parts_supplier):
                raise ValidationError(_("Part Vendor must be a company-compatible Parts Supplier."))

    def _destination_location(self):
        self.ensure_one()
        location = self.company_id.fleetone_repair_consumption_location_id
        if not location:
            raise UserError(_("Configure FleetOne Repair Consumption Location in Settings."))
        if not location.active or location.usage != "inventory":
            raise UserError(_("Repair Consumption Location must be an active Inventory/Loss location."))
        if location.company_id and location.company_id != self.company_id:
            raise UserError(_("Repair Consumption Location must be shared or belong to the Repair Order company."))
        return location

    def _warehouse(self):
        self.ensure_one()
        warehouse = self.source_location_id.warehouse_id or self.company_id.fleetone_inventory_default_warehouse_id
        if not warehouse:
            warehouse = self.env["stock.warehouse"].search([("company_id", "=", self.company_id.id)], limit=1)
        if not warehouse:
            raise UserError(_("No Stock Warehouse is available for this company."))
        return warehouse

    def _set_state(self, state, **extra):
        return self.with_context(_fleetone_repair_internal_token=_REPAIR_INTERNAL_TOKEN).write({"state": state, **extra})

    def action_issue(self):
        require_repair_user(self.env)
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only Draft Part lines can be issued."))
            rec._validate_part()
            if rec.from_vendor:
                rec._create_part_transaction("vendor_issue", rec.quantity)
                rec._set_state("issued")
                rec.repair_order_id._log_update("part_issued", _("Vendor Part %s issued.") % rec.part_id.display_name)
                continue

            rec._compute_inventory_snapshot()
            if rec.quantity > rec.available_quantity:
                raise UserError(
                    _("Not enough available stock for %s. Requested: %s, Available: %s")
                    % (rec.part_id.display_name, rec.quantity, rec.available_quantity)
                )
            if not rec.unit_cost and rec.inventory_average_cost:
                rec.with_context(_fleetone_repair_internal_token=_REPAIR_INTERNAL_TOKEN).write(
                    {"unit_cost": rec.inventory_average_cost}
                )
            destination = rec._destination_location()
            warehouse = rec._warehouse()
            picking = self.env["stock.picking"].create({
                "picking_type_id": warehouse.out_type_id.id,
                "location_id": rec.source_location_id.id,
                "location_dest_id": destination.id,
                "origin": rec.repair_order_id.name,
            })
            move = self.env["stock.move"].create({
                "name": rec.part_id.display_name,
                "product_id": rec.product_id.id,
                "product_uom_qty": rec.quantity,
                "product_uom": rec.uom_id.id,
                "picking_id": picking.id,
                "location_id": rec.source_location_id.id,
                "location_dest_id": destination.id,
                "price_unit": rec.unit_cost,
                "fleetone_part_id": rec.part_id.id,
                "fleetone_vehicle_id": rec.vehicle_id.id,
            })
            picking.action_confirm()
            picking.action_assign()
            rec._set_state("pending_issue", picking_id=picking.id, stock_move_id=move.id)
            rec.repair_order_id._log_update(
                "part_issued",
                _("Stock issue prepared for Part %s; validate Picking %s, then Sync Issue.")
                % (rec.part_id.display_name, picking.name),
            )
            return {"type": "ir.actions.act_window", "res_model": "stock.picking",
                    "res_id": picking.id, "view_mode": "form", "target": "current"}
        return True

    def action_sync_issue(self):
        require_repair_user(self.env)
        for rec in self:
            if rec.state != "pending_issue":
                raise UserError(_("Sync Issue is only available for a Pending Stock Issue."))
            if not rec.picking_id or rec.picking_id.state != "done":
                raise UserError(_("Linked Stock Picking must be Done first."))
            move = rec.stock_move_id or rec.picking_id.move_ids.filtered(lambda m: m.product_id == rec.product_id)[:1]
            rec._finalize_stock_issue(rec.picking_id, move)
        return True

    def _finalize_stock_issue(self, picking, move):
        self.ensure_one()
        if self.state == "issued":
            return True
        actual = move.quantity if move else self.quantity
        self._create_inventory_ledger(-actual, picking, move, picking.location_id, picking.location_dest_id)
        self._create_part_transaction("issue", actual, picking, move)
        self._set_state("issued", picking_id=picking.id, stock_move_id=move.id if move else False)
        self.repair_order_id._log_update("part_issued", _("Part %s issued from Stock.") % self.part_id.display_name)
        return True

    def _create_inventory_ledger(self, signed_quantity, picking, move, location_from, location_to):
        if _LEDGER_CREATE_TOKEN is None:
            raise UserError(_("Inventory ledger owner capability is unavailable."))
        self._compute_inventory_snapshot()
        tx_model = self.env["fleetone.inventory.transaction"]
        if tx_model.search_count([
            ("source_model", "=", self._name),
            ("source_res_id", "=", self.id),
            ("part_id", "=", self.part_id.id),
            ("stock_move_id", "=", move.id if move else False),
        ]):
            return True
        tx_model.create_from_owner({
            "company_id": self.company_id.id,
            "transaction_date": fields.Datetime.now(),
            "transaction_type": "repair",
            "part_id": self.part_id.id,
            "location_from_id": location_from.id if location_from else False,
            "location_to_id": location_to.id if location_to else False,
            "quantity": signed_quantity,
            "quantity_before": self.available_quantity - signed_quantity,
            "quantity_after": self.available_quantity,
            "unit_cost": self.unit_cost,
            "cost_before": self.inventory_average_cost,
            "cost_after": self.inventory_average_cost,
            "vehicle_id": self.vehicle_id.id,
            "picking_id": picking.id if picking else False,
            "stock_move_id": move.id if move else False,
            "source_model": self._name,
            "source_res_id": self.id,
            "source_reference": self.repair_order_id.name,
        }, _LEDGER_CREATE_TOKEN)
        return True

    def action_return(self):
        require_repair_user(self.env)
        for rec in self:
            if rec.state != "issued":
                raise UserError(_("Only Issued Parts can be returned."))
            if rec.from_vendor:
                rec._create_part_transaction("vendor_return", -rec.quantity)
                rec._set_state("returned")
                rec.repair_order_id._log_update("part_returned", _("Vendor Part %s returned.") % rec.part_id.display_name)
                continue

            consumption = rec._destination_location()
            warehouse = rec._warehouse()
            picking = self.env["stock.picking"].create({
                "picking_type_id": warehouse.in_type_id.id,
                "location_id": consumption.id,
                "location_dest_id": rec.source_location_id.id,
                "origin": rec.repair_order_id.name,
            })
            move = self.env["stock.move"].create({
                "name": _("Return %s") % rec.part_id.display_name,
                "product_id": rec.product_id.id,
                "product_uom_qty": rec.quantity,
                "product_uom": rec.uom_id.id,
                "picking_id": picking.id,
                "location_id": consumption.id,
                "location_dest_id": rec.source_location_id.id,
                "price_unit": rec.unit_cost,
                "fleetone_part_id": rec.part_id.id,
                "fleetone_vehicle_id": rec.vehicle_id.id,
            })
            picking.action_confirm()
            picking.action_assign()
            rec._set_state("pending_return", picking_id=picking.id, stock_move_id=move.id)
            rec.repair_order_id._log_update(
                "part_returned",
                _("Stock return prepared for Part %s; validate Picking %s, then Sync Return.")
                % (rec.part_id.display_name, picking.name),
            )
            return {"type": "ir.actions.act_window", "res_model": "stock.picking",
                    "res_id": picking.id, "view_mode": "form", "target": "current"}
        return True

    def action_sync_return(self):
        require_repair_user(self.env)
        for rec in self:
            if rec.state != "pending_return":
                raise UserError(_("Sync Return is only available for a Pending Stock Return."))
            if not rec.picking_id or rec.picking_id.state != "done":
                raise UserError(_("Linked Return Picking must be Done first."))
            move = rec.stock_move_id or rec.picking_id.move_ids.filtered(lambda m: m.product_id == rec.product_id)[:1]
            rec._create_inventory_ledger(rec.quantity, rec.picking_id, move, rec.picking_id.location_id, rec.source_location_id)
            rec._create_part_transaction("return", -rec.quantity, rec.picking_id, move)
            rec._set_state("returned")
            rec.repair_order_id._log_update("part_returned", _("Part %s returned to Stock.") % rec.part_id.display_name)
        return True

    def action_cancel_pending_stock(self):
        """Safely unwind a prepared Picking that has not been validated."""
        require_repair_user(self.env)
        for rec in self:
            if rec.state not in ("pending_issue", "pending_return"):
                raise UserError(_("Only a Pending Issue/Return can be reset."))
            if rec.picking_id and rec.picking_id.state == "done":
                raise UserError(_("A Done Stock Picking cannot be reset; use Sync Issue/Return first."))
            if rec.picking_id and rec.picking_id.state != "cancel":
                rec.picking_id.action_cancel()
            previous = rec.state
            fallback = "draft" if previous == "pending_issue" else "issued"
            rec._set_state(fallback, picking_id=False, stock_move_id=False)
            rec.repair_order_id._log_update(
                "edited",
                _("Pending Stock %s cancelled for Part %s.")
                % ("issue" if previous == "pending_issue" else "return", rec.part_id.display_name),
            )
        return True

    def action_cancel_line(self):
        require_repair_user(self.env)
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only Draft Part lines can be cancelled."))
            rec._set_state("cancelled")
        return True

    def _create_part_transaction(self, transaction_type, quantity, picking=False, move=False):
        self.ensure_one()
        return self.env["fleetone.repair.part.transaction"]._create_from_part_line(
            self, transaction_type, quantity, picking, move
        )

    def action_open_picking(self):
        self.ensure_one()
        if not self.picking_id:
            return False
        return {"type": "ir.actions.act_window", "res_model": "stock.picking", "res_id": self.picking_id.id, "view_mode": "form"}

