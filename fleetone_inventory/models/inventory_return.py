# -*- coding: utf-8 -*-
"""FleetWise-style Vendor Return backed by Odoo Stock."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import _LEDGER_CREATE_TOKEN
from .inventory_master import _INVENTORY_MASTER_OWNER_TOKEN
from .stock_extensions import _STOCK_DOCUMENT_LINK_TOKEN


_RETURN_LINE_INTERNAL_TOKEN = object()


class FleetOneInventoryReturn(models.Model):
    _name = "fleetone.inventory.return"
    _description = "FleetOne Inventory Vendor Return"
    _inherit = "fleetone.inventory.document.mixin"
    _order = "transaction_date desc, id desc"

    _inventory_sequence_code = "fleetone.inventory.return"

    _document_company_unique = models.Constraint(
        "UNIQUE(name, company_id)",
        "Vendor Return document number must be unique per company.",
    )
    _freight_nonnegative = models.Constraint(
        "CHECK(freight_amount >= 0)", "Freight Amount cannot be negative."
    )
    _tax_rate_nonnegative = models.Constraint(
        "CHECK(tax_rate >= 0)", "Tax Rate cannot be negative."
    )

    vendor_id = fields.Many2one(
        "fleetone.vendor",
        required=True,
        ondelete="restrict",
        tracking=True,
        check_company=True,
        domain="[('company_id', '=', company_id), ('active', '=', True), ('is_parts_supplier', '=', True)]",
    )
    location_id = fields.Many2one(
        "stock.location",
        string="Return From",
        required=True,
        ondelete="restrict",
        tracking=True,
        check_company=True,
        domain="[('usage', '=', 'internal'), ('company_id', 'in', (False, company_id))]",
    )
    reason = fields.Char(required=True, tracking=True)
    vendor_reference = fields.Char(string="RMA / Vendor Reference", tracking=True)
    currency_id = fields.Many2one("res.currency", related="company_id.currency_id", readonly=True)
    freight_amount = fields.Monetary(
        string="Freight",
        currency_field="currency_id",
        default=0.0,
        tracking=True,
    )
    tax_rate = fields.Float(string="Tax Rate (%)", digits=(16, 6), default=0.0, tracking=True)
    untaxed_amount = fields.Monetary(compute="_compute_amounts", currency_field="currency_id")
    tax_amount = fields.Monetary(compute="_compute_amounts", currency_field="currency_id")
    total_amount = fields.Monetary(compute="_compute_amounts", currency_field="currency_id")
    line_ids = fields.One2many(
        "fleetone.inventory.return.line", "return_id", string="Return Lines", copy=True
    )
    picking_id = fields.Many2one(
        "stock.picking",
        string="Odoo Return Transfer",
        readonly=True,
        copy=False,
        ondelete="restrict",
    )
    transaction_count = fields.Integer(compute="_compute_transaction_count")

    @api.depends("line_ids.subtotal", "tax_rate", "freight_amount")
    def _compute_amounts(self):
        for rec in self:
            untaxed = sum(rec.line_ids.mapped("subtotal"))
            tax = untaxed * rec.tax_rate / 100.0
            rec.untaxed_amount = untaxed
            rec.tax_amount = tax
            rec.total_amount = untaxed + tax + rec.freight_amount

    @api.model_create_multi
    def create(self, vals_list):
        if any(vals.get("picking_id") for vals in vals_list):
            raise AccessError(_("Odoo Return Transfer linkage is controlled by the Vendor Return workflow."))
        Vendor = self.env["fleetone.vendor"]
        for vals in vals_list:
            if vals.get("vendor_id") and "tax_rate" not in vals:
                vals["tax_rate"] = Vendor.browse(vals["vendor_id"]).tax_rate or 0.0
        return super().create(vals_list)

    def write(self, vals):
        if "picking_id" in vals:
            raise AccessError(_("Odoo Return Transfer linkage is controlled by the Vendor Return workflow."))
        locked = {
            "vendor_id", "location_id", "vendor_reference", "reason", "freight_amount", "tax_rate"
        }
        if locked.intersection(vals) and any(rec.state != "draft" for rec in self):
            raise AccessError(_("Vendor Return business identity is locked once the document leaves Draft."))
        return super().write(vals)

    @api.onchange("vendor_id")
    def _onchange_vendor_id(self):
        for rec in self:
            if rec.vendor_id:
                rec.tax_rate = rec.vendor_id.tax_rate or 0.0

    @api.constrains("company_id", "vendor_id", "location_id")
    def _check_header(self):
        for rec in self:
            if (
                not rec.vendor_id.active
                or rec.vendor_id.company_id != rec.company_id
                or not rec.vendor_id.is_parts_supplier
            ):
                raise ValidationError(_("Vendor Return requires a company-compatible Parts Supplier."))
            if not rec.location_id.active:
                raise ValidationError(_("Return source location must be active."))
            if rec.location_id.usage != "internal":
                raise ValidationError(_("Return source must be an internal stock location."))
            if not rec.location_id.fleetone_inventory_enabled:
                raise ValidationError(_("Enable FleetOne Inventory on the return location first."))
            if rec.location_id.company_id and rec.location_id.company_id != rec.company_id:
                raise ValidationError(_("Return source must belong to the document company."))

    def _check_ready_prerequisites(self):
        super()._check_ready_prerequisites()
        self.ensure_one()
        self._check_header()
        if not (self.reason or "").strip():
            raise ValidationError(_("Return Reason is required."))
        if not self.line_ids:
            raise ValidationError(_("Add at least one Part before continuing."))
        seen_parts = set()
        for line in self.line_ids:
            if line.part_id.id in seen_parts:
                raise ValidationError(_("A Part can only appear once in a Vendor Return document."))
            seen_parts.add(line.part_id.id)
            if line.quantity <= 0:
                raise ValidationError(_("Return Quantity must be greater than zero."))
            if line.unit_cost < 0:
                raise ValidationError(_("Return Unit Cost cannot be negative."))
            if line.part_id.company_id != self.company_id:
                raise ValidationError(_("Every returned Part must belong to the document company."))
            if line.part_id.state != "active":
                raise ValidationError(_("Every returned Part must be Active."))
        return True

    def _warehouse(self):
        self.ensure_one()
        warehouse = self.location_id.warehouse_id or self.company_id.fleetone_inventory_default_warehouse_id
        if not warehouse:
            warehouse = self.env["stock.warehouse"].search(
                [("company_id", "=", self.company_id.id)], limit=1
            )
        if not warehouse:
            raise UserError(_("No warehouse is available for this company."))
        return warehouse

    def _prepare_cost_snapshots(self):
        self.ensure_one()
        Master = self.env["fleetone.inventory.master"]
        for line in self.line_ids:
            if line.cost_snapshot_taken:
                continue
            profile = Master.get_or_create_controlled_profile(
                line.part_id,
                self.location_id,
                preferred_vendor=self.vendor_id,
                token=_INVENTORY_MASTER_OWNER_TOKEN,
            )
            quantity_before = profile.quantity_on_hand
            if line.uom_id.compare(line.quantity, quantity_before) > 0:
                raise ValidationError(_(
                    "Cannot return %(qty)s %(uom)s of %(part)s; only %(available)s is on hand at this location.",
                    qty=line.quantity,
                    uom=line.uom_id.display_name,
                    part=line.part_id.display_name,
                    available=quantity_before,
                ))
            line.with_context(
                _fleetone_return_line_internal_token=_RETURN_LINE_INTERNAL_TOKEN
            ).write({
                "inventory_master_id": profile.id,
                "quantity_before": quantity_before,
                "average_cost_before": profile.average_cost,
                "cost_snapshot_taken": True,
            })

    def _create_return_picking(self):
        self.ensure_one()
        warehouse = self._warehouse()
        picking_type = warehouse.out_type_id
        destination = self.env.ref("stock.stock_location_suppliers")
        picking = self.env["stock.picking"].with_context(
            _fleetone_inventory_stock_link_token=_STOCK_DOCUMENT_LINK_TOKEN
        ).create({
            "picking_type_id": picking_type.id,
            "partner_id": self.vendor_id.partner_id.id,
            "location_id": self.location_id.id,
            "location_dest_id": destination.id,
            "origin": self.name,
            "fleetone_return_id": self.id,
        })
        for line in self.line_ids:
            self.env["stock.move"].create({
                "name": line.part_id.name,
                "product_id": line.product_id.id,
                "product_uom_qty": line.quantity,
                "product_uom": line.uom_id.id,
                "price_unit": line.unit_cost,
                "picking_id": picking.id,
                "location_id": self.location_id.id,
                "location_dest_id": destination.id,
                "fleetone_part_id": line.part_id.id,
            })
        super(FleetOneInventoryReturn, self).write({"picking_id": picking.id})
        return picking

    def _has_posted_stock_evidence(self):
        self.ensure_one()
        return bool(self.picking_id and self.picking_id.state == "done")

    def action_post(self):
        self._require_inventory_user()
        for rec in self:
            if rec.state == "draft":
                rec.action_mark_ready()
            if rec.state not in ("ready", "waiting_stock"):
                raise UserError(_("Only Ready or Waiting Vendor Returns can be posted."))
            rec._check_ready_prerequisites()
            rec._prepare_cost_snapshots()
            picking = rec.picking_id or rec._create_return_picking()
            if picking.state == "done":
                rec._finalize_posting()
                continue
            result = picking.button_validate()
            if isinstance(result, dict) or picking.state != "done":
                rec._set_inventory_state("waiting_stock")
                return result if isinstance(result, dict) else rec.action_open_picking()
            rec._finalize_posting()
        return True

    def action_sync_stock_result(self):
        self._require_inventory_user()
        for rec in self:
            if rec.state != "waiting_stock":
                raise UserError(_("Only documents waiting for Odoo Stock can be synchronized."))
            if not rec.picking_id or rec.picking_id.state != "done":
                raise UserError(_("The linked Odoo Return Transfer is not Done yet."))
            rec._finalize_posting()
        return True

    def _finalize_posting(self):
        self.ensure_one()
        if self.env["fleetone.inventory.transaction"].search_count([
            ("source_model", "=", self._name),
            ("source_res_id", "=", self.id),
        ]):
            if self.state != "posted":
                self._mark_posted()
            return True

        moves_by_product = {
            move.product_id.id: move
            for move in self.picking_id.move_ids
            if move.state != "cancel"
        }
        vals_list = []
        for line in self.line_ids:
            move = moves_by_product.get(line.product_id.id)
            if not move or move.state != "done":
                raise UserError(_("Every Vendor Return line must have a completed Odoo Stock Move."))
            actual_qty = move.quantity
            if line.uom_id.compare(actual_qty, line.quantity) != 0:
                raise UserError(_(
                    "Vendor Return is an all-at-once transaction. The completed quantity for %(part)s "
                    "does not equal the FleetOne return quantity.",
                    part=line.part_id.display_name,
                ))

            old_qty = line.quantity_before
            old_cost = line.average_cost_before
            new_qty = old_qty - actual_qty
            if new_qty < 0:
                raise ValidationError(_("Vendor Return cannot produce a negative location quantity."))
            if new_qty:
                remaining_value = (old_qty * old_cost) - (actual_qty * line.unit_cost)
                if remaining_value < -0.000001:
                    raise ValidationError(_(
                        "Return cost for %(part)s would make the remaining FleetWise inventory value negative. "
                        "Use an Inventory Cost Adjustment first if the cost basis must be corrected.",
                        part=line.part_id.display_name,
                    ))
                new_cost = max(remaining_value / new_qty, 0.0)
            else:
                new_cost = 0.0

            line.inventory_master_id.apply_controlled_average_cost(
                new_cost,
                new_qty,
                token=_INVENTORY_MASTER_OWNER_TOKEN,
            )
            vals_list.append({
                "company_id": self.company_id.id,
                "transaction_date": self.transaction_date,
                "transaction_type": "return",
                "part_id": line.part_id.id,
                "location_from_id": self.location_id.id,
                "quantity": -actual_qty,
                "quantity_before": old_qty,
                "quantity_after": new_qty,
                "unit_cost": line.unit_cost,
                "cost_before": old_cost,
                "cost_after": new_cost,
                "vendor_id": self.vendor_id.id,
                "picking_id": self.picking_id.id,
                "stock_move_id": move.id,
                "source_model": self._name,
                "source_res_id": self.id,
                "source_reference": self.vendor_reference or self.name,
                "note": self.reason,
            })
        self.env["fleetone.inventory.transaction"].create_from_owner(
            vals_list, _LEDGER_CREATE_TOKEN
        )
        self._mark_posted()
        return True

    def _compute_transaction_count(self):
        Transaction = self.env["fleetone.inventory.transaction"]
        for rec in self:
            rec.transaction_count = Transaction.search_count([
                ("source_model", "=", rec._name),
                ("source_res_id", "=", rec.id),
            ])

    def action_open_picking(self):
        self.ensure_one()
        if not self.picking_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "res_model": "stock.picking",
            "res_id": self.picking_id.id,
            "view_mode": "form",
        }

    def action_view_transactions(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.inventory.transaction",
            "view_mode": "list,form",
            "domain": [("source_model", "=", self._name), ("source_res_id", "=", self.id)],
        }


class FleetOneInventoryReturnLine(models.Model):
    _name = "fleetone.inventory.return.line"
    _description = "FleetOne Inventory Return Line"
    _order = "id"

    return_id = fields.Many2one(
        "fleetone.inventory.return", required=True, ondelete="cascade", index=True
    )
    company_id = fields.Many2one(related="return_id.company_id", store=True, index=True)
    part_id = fields.Many2one(
        "fleetone.part",
        required=True,
        ondelete="restrict",
        check_company=True,
        domain="[('company_id', '=', company_id), ('state', '=', 'active')]",
    )
    product_id = fields.Many2one(
        "product.product", related="part_id.product_id", store=True, index=True
    )
    uom_id = fields.Many2one("uom.uom", related="product_id.uom_id", store=True)
    quantity = fields.Float(required=True, digits="Product Unit", default=1.0)
    unit_cost = fields.Float(required=True, digits="Product Price", default=0.0)
    subtotal = fields.Monetary(compute="_compute_subtotal", currency_field="currency_id")
    currency_id = fields.Many2one("res.currency", related="company_id.currency_id")
    inventory_master_id = fields.Many2one(
        "fleetone.inventory.master", readonly=True, copy=False, ondelete="restrict"
    )
    quantity_before = fields.Float(digits="Product Unit", readonly=True, copy=False)
    average_cost_before = fields.Float(digits="Product Price", readonly=True, copy=False)
    cost_snapshot_taken = fields.Boolean(readonly=True, copy=False)
    note = fields.Char()

    _positive_qty = models.Constraint(
        "CHECK(quantity > 0)", "Return Quantity must be greater than zero."
    )
    _nonnegative_cost = models.Constraint(
        "CHECK(unit_cost >= 0)", "Return Unit Cost cannot be negative."
    )

    @api.depends("quantity", "unit_cost")
    def _compute_subtotal(self):
        for rec in self:
            rec.subtotal = rec.quantity * rec.unit_cost

    @api.onchange("part_id", "return_id.location_id")
    def _onchange_part_id(self):
        for line in self:
            if not line.part_id:
                continue
            profile = self.env["fleetone.inventory.master"].search([
                ("part_id", "=", line.part_id.id),
                ("location_id", "=", line.return_id.location_id.id),
                ("company_id", "=", line.company_id.id),
            ], limit=1)
            line.unit_cost = (
                profile.average_cost
                if profile
                else line.part_id.product_id.with_company(line.company_id).standard_price
            )

    @api.model_create_multi
    def create(self, vals_list):
        protected = {
            "inventory_master_id", "quantity_before", "average_cost_before", "cost_snapshot_taken"
        }
        trusted = self.env.context.get(
            "_fleetone_return_line_internal_token"
        ) is _RETURN_LINE_INTERNAL_TOKEN
        if not trusted and any(protected.intersection(vals) for vals in vals_list):
            raise AccessError(_("Vendor Return cost snapshots are workflow-controlled."))
        parent_ids = [vals.get("return_id") for vals in vals_list if vals.get("return_id")]
        parents = self.env["fleetone.inventory.return"].browse(parent_ids)
        if any(parent.state != "draft" for parent in parents):
            raise AccessError(_("Return Lines can only be created while the document is Draft."))
        return super().create(vals_list)

    def write(self, vals):
        protected = {
            "inventory_master_id", "quantity_before", "average_cost_before", "cost_snapshot_taken"
        }
        trusted = self.env.context.get(
            "_fleetone_return_line_internal_token"
        ) is _RETURN_LINE_INTERNAL_TOKEN
        if protected.intersection(vals) and not trusted:
            raise AccessError(_("Vendor Return cost snapshots are workflow-controlled."))
        if not trusted and any(line.return_id.state != "draft" for line in self):
            raise AccessError(_("Return Lines are editable only while the document is Draft."))
        return super().write(vals)

    def unlink(self):
        if any(line.return_id.state != "draft" for line in self):
            raise AccessError(_("Return Lines can only be deleted while the document is Draft."))
        return super().unlink()

    def action_open_part(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.part",
            "res_id": self.part_id.id,
            "view_mode": "form",
        }

    def action_open_inventory_master(self):
        self.ensure_one()
        if not self.inventory_master_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "res_model": "fleetone.inventory.master",
            "res_id": self.inventory_master_id.id,
            "view_mode": "form",
        }

