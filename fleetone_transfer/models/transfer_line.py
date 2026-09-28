
# -*- coding: utf-8 -*-
"""FleetOne Inventory Transfer line and cost/quantity evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

from .common import _TRANSFER_LINE_INTERNAL_TOKEN


class FleetOneInventoryTransferLine(models.Model):
    _name = "fleetone.inventory.transfer.line"
    _description = "FleetOne Inventory Transfer Line"
    _order = "id"

    transfer_id = fields.Many2one(
        "fleetone.inventory.transfer",
        required=True,
        ondelete="cascade",
        index=True,
    )
    company_id = fields.Many2one(
        "res.company",
        related="transfer_id.company_id",
        store=True,
        index=True,
        readonly=True,
    )
    source_location_id = fields.Many2one(
        "stock.location",
        related="transfer_id.source_location_id",
        store=True,
        index=True,
        readonly=True,
    )
    destination_location_id = fields.Many2one(
        "stock.location",
        related="transfer_id.destination_location_id",
        store=True,
        index=True,
        readonly=True,
    )
    part_id = fields.Many2one(
        "fleetone.part",
        string="Part",
        required=True,
        ondelete="restrict",
        index=True,
        check_company=True,
        domain="[('company_id', '=', company_id), ('state', '=', 'active')]",
    )
    product_id = fields.Many2one(
        "product.product",
        related="part_id.product_id",
        store=True,
        index=True,
        readonly=True,
    )
    uom_id = fields.Many2one(
        "uom.uom",
        related="product_id.uom_id",
        store=True,
        readonly=True,
    )
    quantity = fields.Float(
        string="Transfer Quantity",
        required=True,
        default=1.0,
        digits="Product Unit",
    )
    note = fields.Char(string="Line Note")

    source_inventory_master_id = fields.Many2one(
        "fleetone.inventory.master",
        string="Source Inventory Profile",
        readonly=True,
        copy=False,
        ondelete="restrict",
    )
    destination_inventory_master_id = fields.Many2one(
        "fleetone.inventory.master",
        string="Destination Inventory Profile",
        readonly=True,
        copy=False,
        ondelete="restrict",
    )
    stock_move_id = fields.Many2one(
        "stock.move",
        string="Odoo Stock Move",
        readonly=True,
        copy=False,
        ondelete="restrict",
    )

    source_on_hand_now = fields.Float(
        compute="_compute_live_inventory",
        string="Source On Hand",
        digits="Product Unit",
    )
    source_available_now = fields.Float(
        compute="_compute_live_inventory",
        string="Source Available",
        digits="Product Unit",
    )
    source_average_cost_now = fields.Float(
        compute="_compute_live_inventory",
        string="Source Avg. Cost",
        digits="Product Price",
    )
    destination_on_hand_now = fields.Float(
        compute="_compute_live_inventory",
        string="Destination On Hand",
        digits="Product Unit",
    )
    destination_average_cost_now = fields.Float(
        compute="_compute_live_inventory",
        string="Destination Avg. Cost",
        digits="Product Price",
    )

    source_quantity_before = fields.Float(
        digits="Product Unit", readonly=True, copy=False
    )
    source_available_before = fields.Float(
        digits="Product Unit", readonly=True, copy=False
    )
    source_quantity_after = fields.Float(
        digits="Product Unit", readonly=True, copy=False
    )
    source_average_cost = fields.Float(
        digits="Product Price", readonly=True, copy=False
    )
    destination_quantity_before = fields.Float(
        digits="Product Unit", readonly=True, copy=False
    )
    destination_quantity_after = fields.Float(
        digits="Product Unit", readonly=True, copy=False
    )
    destination_average_cost_before = fields.Float(
        digits="Product Price", readonly=True, copy=False
    )
    destination_average_cost_after = fields.Float(
        digits="Product Price", readonly=True, copy=False
    )
    actual_quantity = fields.Float(
        digits="Product Unit", readonly=True, copy=False
    )
    currency_id = fields.Many2one(
        "res.currency", related="company_id.currency_id", readonly=True
    )
    transfer_value = fields.Monetary(
        string="Transfer Value",
        compute="_compute_transfer_value",
        currency_field="currency_id",
    )

    _positive_quantity = models.Constraint(
        "CHECK(quantity > 0)",
        "Transfer Quantity must be greater than zero.",
    )
    _part_once_per_transfer = models.Constraint(
        "UNIQUE(transfer_id, part_id)",
        "A Part can only appear once in the same Inventory Transfer.",
    )

    @api.depends(
        "quantity",
        "source_average_cost",
        "source_average_cost_now",
        "transfer_id.state",
    )
    def _compute_transfer_value(self):
        for line in self:
            unit_cost = (
                line.source_average_cost
                if line.transfer_id.state == "posted"
                else line.source_average_cost_now
            )
            line.transfer_value = line.quantity * unit_cost

    @api.depends("part_id", "source_location_id", "destination_location_id")
    def _compute_live_inventory(self):
        Master = self.env["fleetone.inventory.master"]
        for line in self:
            line.source_on_hand_now = 0.0
            line.source_available_now = 0.0
            line.source_average_cost_now = 0.0
            line.destination_on_hand_now = 0.0
            line.destination_average_cost_now = 0.0
            if not line.part_id:
                continue

            # Inventory Master defaults to the product company cost when a
            # location profile is first created. Showing the same fallback here
            # avoids a misleading zero value before the first availability check.
            fallback_cost = line.product_id.with_company(line.company_id).standard_price
            line.source_average_cost_now = fallback_cost
            line.destination_average_cost_now = fallback_cost

            source = line.source_inventory_master_id or Master.search([
                ("company_id", "=", line.company_id.id),
                ("part_id", "=", line.part_id.id),
                ("location_id", "=", line.source_location_id.id),
            ], limit=1)
            destination = line.destination_inventory_master_id or Master.search([
                ("company_id", "=", line.company_id.id),
                ("part_id", "=", line.part_id.id),
                ("location_id", "=", line.destination_location_id.id),
            ], limit=1)
            if source:
                line.source_on_hand_now = source.quantity_on_hand
                line.source_available_now = source.available_quantity
                line.source_average_cost_now = source.average_cost
            if destination:
                line.destination_on_hand_now = destination.quantity_on_hand
                line.destination_average_cost_now = destination.average_cost

    @api.model_create_multi
    def create(self, vals_list):
        protected = self._protected_evidence_fields()
        trusted = (
            self.env.context.get("_fleetone_transfer_line_internal_token")
            is _TRANSFER_LINE_INTERNAL_TOKEN
        )
        if not trusted and any(protected.intersection(vals) for vals in vals_list):
            raise AccessError(_("Transfer posting evidence is workflow-controlled."))
        parent_ids = [vals.get("transfer_id") for vals in vals_list if vals.get("transfer_id")]
        parents = self.env["fleetone.inventory.transfer"].browse(parent_ids)
        if any(parent.state != "draft" for parent in parents):
            raise AccessError(_("Transfer Lines can only be created while the transfer is Draft."))
        records = super().create(vals_list)
        records._validate_business_line(check_available=False)
        return records

    def write(self, vals):
        protected = self._protected_evidence_fields()
        trusted = (
            self.env.context.get("_fleetone_transfer_line_internal_token")
            is _TRANSFER_LINE_INTERNAL_TOKEN
        )
        if protected.intersection(vals) and not trusted:
            raise AccessError(_("Transfer posting evidence is workflow-controlled."))
        if not trusted and any(line.transfer_id.state != "draft" for line in self):
            raise AccessError(_("Transfer Lines are editable only while the transfer is Draft."))
        result = super().write(vals)
        if not trusted:
            self._validate_business_line(check_available=False)
        return result

    def unlink(self):
        if any(line.transfer_id.state != "draft" for line in self):
            raise AccessError(_("Transfer Lines can only be deleted while the transfer is Draft."))
        return super().unlink()

    @api.model
    def _protected_evidence_fields(self):
        return {
            "source_inventory_master_id",
            "destination_inventory_master_id",
            "stock_move_id",
            "source_quantity_before",
            "source_available_before",
            "source_quantity_after",
            "source_average_cost",
            "destination_quantity_before",
            "destination_quantity_after",
            "destination_average_cost_before",
            "destination_average_cost_after",
            "actual_quantity",
        }

    def _internal_write(self, vals):
        return self.with_context(
            _fleetone_transfer_line_internal_token=_TRANSFER_LINE_INTERNAL_TOKEN
        ).write(vals)

    def _validate_business_line(self, check_available=False):
        for line in self:
            if not line.transfer_id:
                continue
            if line.quantity <= 0:
                raise ValidationError(_("Transfer Quantity must be greater than zero."))
            if not line.part_id:
                raise ValidationError(_("Part is required."))
            if line.part_id.company_id != line.company_id:
                raise ValidationError(_("Every transferred Part must belong to the transfer company."))
            if line.part_id.state != "active":
                raise ValidationError(_("Every transferred Part must be Active."))
            if line.source_location_id == line.destination_location_id:
                raise ValidationError(_("Source and destination locations must be different."))
            if check_available:
                profile = line.source_inventory_master_id
                available = profile.available_quantity if profile else line.source_available_now
                on_hand = profile.quantity_on_hand if profile else line.source_on_hand_now
                if on_hand + 0.000001 < line.quantity:
                    raise ValidationError(
                        _(
                            "Not enough on-hand stock for %(part)s. Required %(required)s, on hand %(on_hand)s.",
                            part=line.part_id.display_name,
                            required=line.quantity,
                            on_hand=on_hand,
                        )
                    )
                if available + 0.000001 < line.quantity:
                    raise ValidationError(
                        _(
                            "Not enough unreserved stock for %(part)s. Required %(required)s, available %(available)s.",
                            part=line.part_id.display_name,
                            required=line.quantity,
                            available=available,
                        )
                    )
        return True

    def _validate_reserved_or_available(self):
        """Second concurrency guard after Odoo has attempted reservation."""
        self.ensure_one()
        move = self.stock_move_id
        if not move:
            raise ValidationError(_("Odoo Stock Move is missing."))
        # FleetOne posts transfers all-at-once. Odoo must fully reserve the
        # move before validation; partial reservation is deliberately rejected
        # instead of guessing from mutable quantity/reservation internals.
        if move.state != "assigned":
            raise ValidationError(
                _(
                    "Odoo could not fully reserve %(part)s from %(location)s. "
                    "Resolve the stock/reservation conflict, then retry the transfer.",
                    part=self.part_id.display_name,
                    location=self.source_location_id.display_name,
                )
            )
        return True

    def action_open_part(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Part"),
            "res_model": "fleetone.part",
            "res_id": self.part_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_source_inventory(self):
        self.ensure_one()
        profile = self.source_inventory_master_id or self.env["fleetone.inventory.master"].search([
            ("company_id", "=", self.company_id.id),
            ("part_id", "=", self.part_id.id),
            ("location_id", "=", self.source_location_id.id),
        ], limit=1)
        if not profile:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Source Inventory"),
            "res_model": "fleetone.inventory.master",
            "res_id": profile.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_destination_inventory(self):
        self.ensure_one()
        profile = self.destination_inventory_master_id or self.env["fleetone.inventory.master"].search([
            ("company_id", "=", self.company_id.id),
            ("part_id", "=", self.part_id.id),
            ("location_id", "=", self.destination_location_id.id),
        ], limit=1)
        if not profile:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Destination Inventory"),
            "res_model": "fleetone.inventory.master",
            "res_id": profile.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_stock_move(self):
        self.ensure_one()
        if not self.stock_move_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Odoo Stock Move"),
            "res_model": "stock.move",
            "res_id": self.stock_move_id.id,
            "view_mode": "form",
            "target": "current",
        }

