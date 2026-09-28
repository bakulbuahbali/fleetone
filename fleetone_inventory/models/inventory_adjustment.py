# -*- coding: utf-8 -*-
"""FleetWise quantity/cost adjustment backed by Odoo Stock.

Physical quantity changes are applied through ``stock.quant`` inventory mode.
Location-level FleetWise average-cost changes stay in the FleetOne Inventory
Master as operational cost evidence; accounting valuation remains Odoo-owned.
"""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tools.float_utils import float_compare

from .common import _LEDGER_CREATE_TOKEN
from .inventory_master import _INVENTORY_MASTER_OWNER_TOKEN


_ADJUSTMENT_LINE_TOKEN = object()
_ADJUSTMENT_INTERNAL_TOKEN = object()


class FleetOneInventoryAdjustment(models.Model):
    _name = "fleetone.inventory.adjustment"
    _description = "FleetOne Inventory Adjustment"
    _inherit = "fleetone.inventory.document.mixin"
    _order = "transaction_date desc, id desc"

    _inventory_sequence_code = "fleetone.inventory.adjustment"

    _document_company_unique = models.Constraint(
        "UNIQUE(name, company_id)",
        "Inventory Adjustment document number must be unique per company.",
    )

    location_id = fields.Many2one(
        "stock.location",
        string="Inventory Location",
        required=True,
        ondelete="restrict",
        tracking=True,
        check_company=True,
        domain="[('usage', '=', 'internal'), ('company_id', 'in', (False, company_id))]",
    )
    reason = fields.Char(required=True, tracking=True)
    line_ids = fields.One2many(
        "fleetone.inventory.adjustment.line",
        "adjustment_id",
        string="Adjustment Lines",
        copy=True,
    )
    transaction_count = fields.Integer(compute="_compute_transaction_count")
    stock_resolution_note = fields.Text(
        readonly=True,
        help="Explains whether Odoo requested conflict resolution before FleetOne can close the adjustment.",
    )

    @api.constrains("company_id", "location_id")
    def _check_location_company(self):
        for rec in self:
            if not rec.location_id.active:
                raise ValidationError(_("Inventory Adjustment location must be active."))
            if rec.location_id.usage != "internal":
                raise ValidationError(_("Inventory Adjustment requires an internal stock location."))
            if not rec.location_id.fleetone_inventory_enabled:
                raise ValidationError(_("Enable FleetOne Inventory on the adjustment location first."))
            if rec.location_id.company_id and rec.location_id.company_id != rec.company_id:
                raise ValidationError(_("Adjustment location must belong to the same company."))

    def write(self, vals):
        if {"location_id", "reason"}.intersection(vals) and any(
            rec.state != "draft" for rec in self
        ):
            raise AccessError(_("Adjustment Location and Reason are locked once the document leaves Draft."))
        if "stock_resolution_note" in vals and self.env.context.get(
            "_fleetone_adjustment_internal_token"
        ) is not _ADJUSTMENT_INTERNAL_TOKEN:
            raise AccessError(_("Stock Resolution Note is controlled by the posting workflow."))
        return super().write(vals)

    def _check_ready_prerequisites(self):
        super()._check_ready_prerequisites()
        self.ensure_one()
        self._check_location_company()
        if not (self.reason or "").strip():
            raise ValidationError(_("Adjustment Reason is required."))
        if not self.line_ids:
            raise ValidationError(_("Add at least one Part before continuing."))
        seen = set()
        for line in self.line_ids:
            key = (line.part_id.id, line.lot_id.id or False)
            if key in seen:
                raise ValidationError(_("The same Part/Lot can only appear once in an Adjustment."))
            seen.add(key)
            if line.part_id.company_id != self.company_id:
                raise ValidationError(_("Every Adjustment Part must belong to the document company."))
            if line.part_id.state != "active":
                raise ValidationError(_("Every adjusted Part must be Active."))
            if line.adjustment_type == "quantity" and line.counted_quantity < 0:
                raise ValidationError(_("Counted Quantity cannot be negative."))
            if line.adjustment_type == "cost":
                if line.lot_id:
                    raise ValidationError(_("Part Cost adjustments are location-level and cannot target a specific Lot/Serial."))
                if line.new_unit_cost < 0:
                    raise ValidationError(_("New Part Cost cannot be negative."))
        return True

    def _get_quant_for_line(self, line, create_if_missing=False):
        Quant = self.env["stock.quant"].with_context(inventory_mode=True)
        domain = [
            ("product_id", "=", line.product_id.id),
            ("location_id", "=", self.location_id.id),
            ("lot_id", "=", line.lot_id.id or False),
            ("package_id", "=", False),
            ("owner_id", "=", False),
        ]
        quant = Quant.search(domain, limit=1)
        if not quant and create_if_missing:
            quant = Quant.create({
                "product_id": line.product_id.id,
                "location_id": self.location_id.id,
                "lot_id": line.lot_id.id or False,
                "inventory_quantity": line.counted_quantity,
            })
        return quant

    def _all_stock_matches_count(self):
        self.ensure_one()
        for line in self.line_ids.filtered(lambda item: item.adjustment_type == "quantity"):
            quant = self._get_quant_for_line(line)
            quantity = quant.quantity if quant else 0.0
            if float_compare(
                quantity,
                line.counted_quantity,
                precision_rounding=line.uom_id.rounding,
            ) != 0:
                return False
        return True

    def _prepare_line_snapshots(self):
        self.ensure_one()
        Master = self.env["fleetone.inventory.master"]
        for line in self.line_ids:
            profile = line.inventory_master_id or Master.get_or_create_controlled_profile(
                line.part_id,
                self.location_id,
                token=_INVENTORY_MASTER_OWNER_TOKEN,
            )
            values = {"inventory_master_id": profile.id}
            if line.adjustment_type == "quantity":
                quant = self._get_quant_for_line(line)
                values["system_quantity"] = quant.quantity if quant else 0.0
            else:
                values["system_quantity"] = profile.quantity_on_hand
            values["system_unit_cost"] = profile.average_cost
            if line.adjustment_type == "cost" and not line.new_unit_cost_set:
                values["new_unit_cost"] = profile.average_cost
                values["new_unit_cost_set"] = True
            line.with_context(
                _fleetone_adjustment_line_token=_ADJUSTMENT_LINE_TOKEN
            ).write(values)

    def _has_posted_stock_evidence(self):
        self.ensure_one()
        return self.state == "posted" or bool(
            self.env["fleetone.inventory.transaction"].search_count([
                ("source_model", "=", self._name),
                ("source_res_id", "=", self.id),
            ])
        )

    def action_post(self):
        self._require_inventory_manager()
        for rec in self:
            if rec.state == "draft":
                rec.action_mark_ready()
            if rec.state not in ("ready", "waiting_stock"):
                raise UserError(_("Only Ready or Waiting for Odoo Stock adjustments can be posted."))
            rec._check_ready_prerequisites()
            rec._prepare_line_snapshots()

            qty_lines = rec.line_ids.filtered(lambda line: line.adjustment_type == "quantity")
            quants = self.env["stock.quant"].with_context(inventory_mode=True)
            for line in qty_lines:
                quant = rec._get_quant_for_line(line, create_if_missing=True)
                # ``system_quantity`` was frozen immediately before physical
                # application.  This preserves the audit before/after pair.
                line.with_context(
                    _fleetone_adjustment_line_token=_ADJUSTMENT_LINE_TOKEN
                ).write({"system_quantity": quant.quantity})
                quant.with_context(inventory_mode=True).write({
                    "inventory_quantity": line.counted_quantity
                })
                quants |= quant

            if quants:
                result = quants.with_context(inventory_mode=True).action_apply_inventory(
                    date=fields.Date.to_date(rec.transaction_date)
                )
                if isinstance(result, dict):
                    rec.with_context(
                        _fleetone_adjustment_internal_token=_ADJUSTMENT_INTERNAL_TOKEN
                    ).write({
                        "stock_resolution_note": _(
                            "Odoo detected an inventory-count conflict. Resolve the Odoo conflict, "
                            "then use Sync Stock Result. Cost adjustments are not applied until the "
                            "physical count is resolved."
                        )
                    })
                    rec._set_inventory_state("waiting_stock")
                    return result

            rec._finalize_posting()
        return True

    def action_sync_stock_result(self):
        self._require_inventory_manager()
        for rec in self:
            if rec.state != "waiting_stock":
                raise UserError(_("Only documents waiting for Odoo Stock can be synchronized."))
            if not rec._all_stock_matches_count():
                raise UserError(_("Odoo stock still does not match all counted quantities."))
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

        vals_list = []
        for line in self.line_ids:
            profile = line.inventory_master_id
            if line.adjustment_type == "quantity":
                difference = line.counted_quantity - line.system_quantity
                quantity_after = profile.quantity_on_hand
                profile.apply_controlled_average_cost(
                    line.system_unit_cost,
                    quantity_after,
                    token=_INVENTORY_MASTER_OWNER_TOKEN,
                )
                if float_compare(
                    difference,
                    0.0,
                    precision_rounding=line.uom_id.rounding,
                ) == 0:
                    continue
                vals_list.append({
                    "company_id": self.company_id.id,
                    "transaction_date": self.transaction_date,
                    "transaction_type": "adjustment",
                    "part_id": line.part_id.id,
                    "location_to_id": self.location_id.id if difference > 0 else False,
                    "location_from_id": self.location_id.id if difference < 0 else False,
                    "quantity": difference,
                    "quantity_before": line.system_quantity,
                    "quantity_after": line.counted_quantity,
                    "unit_cost": line.system_unit_cost,
                    "cost_before": line.system_unit_cost,
                    "cost_after": line.system_unit_cost,
                    "source_model": self._name,
                    "source_res_id": self.id,
                    "source_reference": self.name,
                    "note": self.reason,
                })
            else:
                old_cost = line.system_unit_cost
                new_cost = line.new_unit_cost
                profile.apply_controlled_average_cost(
                    new_cost,
                    profile.quantity_on_hand,
                    token=_INVENTORY_MASTER_OWNER_TOKEN,
                )
                if abs(new_cost - old_cost) <= 0.000001:
                    continue
                vals_list.append({
                    "company_id": self.company_id.id,
                    "transaction_date": self.transaction_date,
                    "transaction_type": "adjustment",
                    "part_id": line.part_id.id,
                    "quantity": 0.0,
                    "quantity_before": line.system_quantity,
                    "quantity_after": line.system_quantity,
                    "unit_cost": new_cost,
                    "cost_before": old_cost,
                    "cost_after": new_cost,
                    "source_model": self._name,
                    "source_res_id": self.id,
                    "source_reference": self.name,
                    "note": _("Cost adjustment: %(reason)s", reason=self.reason),
                })

        if vals_list:
            self.env["fleetone.inventory.transaction"].create_from_owner(
                vals_list, _LEDGER_CREATE_TOKEN
            )
        self.with_context(
            _fleetone_adjustment_internal_token=_ADJUSTMENT_INTERNAL_TOKEN
        ).write({"stock_resolution_note": False})
        self._mark_posted()
        return True

    def _compute_transaction_count(self):
        Transaction = self.env["fleetone.inventory.transaction"]
        for rec in self:
            rec.transaction_count = Transaction.search_count([
                ("source_model", "=", rec._name),
                ("source_res_id", "=", rec.id),
            ])

    def action_view_transactions(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Adjustment Transactions"),
            "res_model": "fleetone.inventory.transaction",
            "view_mode": "list,form",
            "domain": [("source_model", "=", self._name), ("source_res_id", "=", self.id)],
        }

    def action_open_physical_inventory(self):
        self.ensure_one()
        action = self.env["stock.quant"].with_context(inventory_mode=True).action_view_inventory()
        action["domain"] = [
            ("location_id", "child_of", self.location_id.id),
            ("product_id", "in", self.line_ids.product_id.ids),
        ]
        return action


class FleetOneInventoryAdjustmentLine(models.Model):
    _name = "fleetone.inventory.adjustment.line"
    _description = "FleetOne Inventory Adjustment Line"
    _order = "id"

    adjustment_id = fields.Many2one(
        "fleetone.inventory.adjustment", required=True, ondelete="cascade", index=True
    )
    company_id = fields.Many2one(related="adjustment_id.company_id", store=True, index=True)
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
    adjustment_type = fields.Selection(
        [("quantity", "Quantity"), ("cost", "Part Cost")],
        required=True,
        default="quantity",
    )
    lot_id = fields.Many2one(
        "stock.lot",
        ondelete="restrict",
        check_company=True,
        domain="[('product_id', '=', product_id)]",
    )
    inventory_master_id = fields.Many2one(
        "fleetone.inventory.master", readonly=True, copy=False, ondelete="restrict"
    )
    system_quantity = fields.Float(
        string="System Qty Before", digits="Product Unit", readonly=True, copy=False
    )
    counted_quantity = fields.Float(
        string="Counted Qty", digits="Product Unit", required=True, default=0.0
    )
    difference_quantity = fields.Float(
        compute="_compute_differences", digits="Product Unit", string="Qty Difference"
    )
    system_unit_cost = fields.Float(
        string="Current Average Cost", digits="Product Price", readonly=True, copy=False
    )
    new_unit_cost = fields.Float(
        string="New Part Cost", digits="Product Price", default=0.0
    )
    new_unit_cost_set = fields.Boolean(readonly=True, copy=False)
    cost_difference = fields.Float(
        compute="_compute_differences", digits="Product Price", string="Cost Difference"
    )
    note = fields.Char()

    _count_nonnegative = models.Constraint(
        "CHECK(counted_quantity >= 0)", "Counted Quantity cannot be negative."
    )
    _cost_nonnegative = models.Constraint(
        "CHECK(new_unit_cost >= 0)", "New Part Cost cannot be negative."
    )

    @api.depends("counted_quantity", "system_quantity", "new_unit_cost", "system_unit_cost")
    def _compute_differences(self):
        for rec in self:
            rec.difference_quantity = rec.counted_quantity - rec.system_quantity
            rec.cost_difference = rec.new_unit_cost - rec.system_unit_cost

    @api.onchange("adjustment_type", "part_id", "adjustment_id.location_id")
    def _onchange_adjustment_context(self):
        for line in self:
            if line.adjustment_type == "cost":
                line.lot_id = False
            if line.part_id and line.adjustment_id.location_id:
                profile = self.env["fleetone.inventory.master"].search([
                    ("part_id", "=", line.part_id.id),
                    ("location_id", "=", line.adjustment_id.location_id.id),
                    ("company_id", "=", line.company_id.id),
                ], limit=1)
                if profile and line.adjustment_type == "cost":
                    line.new_unit_cost = profile.average_cost

    @api.model_create_multi
    def create(self, vals_list):
        protected = {
            "inventory_master_id", "system_quantity", "system_unit_cost", "new_unit_cost_set"
        }
        trusted = self.env.context.get(
            "_fleetone_adjustment_line_token"
        ) is _ADJUSTMENT_LINE_TOKEN
        if not trusted and any(protected.intersection(vals) for vals in vals_list):
            raise AccessError(_("Adjustment system snapshots are workflow-controlled."))
        parent_ids = [vals.get("adjustment_id") for vals in vals_list if vals.get("adjustment_id")]
        parents = self.env["fleetone.inventory.adjustment"].browse(parent_ids)
        if any(parent.state != "draft" for parent in parents):
            raise AccessError(_("Adjustment Lines can only be created while the document is Draft."))
        return super().create(vals_list)

    def write(self, vals):
        protected = {
            "inventory_master_id", "system_quantity", "system_unit_cost", "new_unit_cost_set"
        }
        trusted = self.env.context.get(
            "_fleetone_adjustment_line_token"
        ) is _ADJUSTMENT_LINE_TOKEN
        if protected.intersection(vals) and not trusted:
            raise AccessError(_("Adjustment system snapshots are workflow-controlled."))
        if not trusted and any(line.adjustment_id.state != "draft" for line in self):
            raise AccessError(_("Adjustment Lines are editable only while the document is Draft."))
        return super().write(vals)

    def unlink(self):
        if any(line.adjustment_id.state != "draft" for line in self):
            raise AccessError(_("Adjustment Lines can only be deleted while the document is Draft."))
        return super().unlink()

    def action_refresh_system_quantity(self):
        """Refresh both FleetWise quantity and average-cost snapshots in Draft."""
        for line in self:
            if line.adjustment_id.state != "draft":
                raise UserError(_("Refresh is available only in Draft."))
            line.adjustment_id._prepare_line_snapshots()
            if line.adjustment_type == "cost":
                line.with_context(
                    _fleetone_adjustment_line_token=_ADJUSTMENT_LINE_TOKEN
                ).write({
                    "new_unit_cost": line.system_unit_cost,
                    "new_unit_cost_set": True,
                })
        return True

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

