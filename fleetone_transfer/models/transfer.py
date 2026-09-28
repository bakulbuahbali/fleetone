
# -*- coding: utf-8 -*-
"""FleetWise-style Inventory Transfer header and posting workflow.

FleetWise Version 6 defines three business steps:
1) choose From and To inventory locations,
2) choose Parts and quantities,
3) post the transfer so inventory is updated.

Odoo Stock is the physical quantity authority. FleetOne adds the business
workflow, source/destination weighted-average-cost evidence, immutable ledger
append, chatter and enterprise navigation.
"""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from odoo.addons.fleetone_inventory.models.common import _LEDGER_CREATE_TOKEN
from odoo.addons.fleetone_inventory.models.inventory_master import (
    _INVENTORY_MASTER_OWNER_TOKEN,
)

from .common import _TRANSFER_INTERNAL_TOKEN, _TRANSFER_STOCK_LINK_TOKEN


class FleetOneInventoryTransfer(models.Model):
    _name = "fleetone.inventory.transfer"
    _description = "FleetOne Inventory Transfer"
    _inherit = "fleetone.inventory.document.mixin"
    _order = "transaction_date desc, id desc"

    _inventory_sequence_code = "fleetone.inventory.transfer"

    source_location_id = fields.Many2one(
        "stock.location",
        string="From Location",
        required=True,
        ondelete="restrict",
        tracking=True,
        check_company=True,
        domain="[('usage', '=', 'internal'), ('fleetone_inventory_enabled', '=', True), ('company_id', 'in', (False, company_id))]",
    )
    destination_location_id = fields.Many2one(
        "stock.location",
        string="To Location",
        required=True,
        ondelete="restrict",
        tracking=True,
        check_company=True,
        domain="[('usage', '=', 'internal'), ('fleetone_inventory_enabled', '=', True), ('company_id', 'in', (False, company_id))]",
    )
    external_reference = fields.Char(
        string="Reference",
        copy=False,
        index=True,
        tracking=True,
        help="Optional dispatch, request, handover, or external reference.",
    )
    line_ids = fields.One2many(
        "fleetone.inventory.transfer.line",
        "transfer_id",
        string="Parts to Transfer",
        copy=True,
    )
    picking_id = fields.Many2one(
        "stock.picking",
        string="Odoo Internal Transfer",
        readonly=True,
        copy=False,
        ondelete="restrict",
    )

    line_count = fields.Integer(compute="_compute_summary")
    total_quantity = fields.Float(
        string="Total Quantity",
        compute="_compute_summary",
        digits="Product Unit",
    )
    total_transfer_value = fields.Monetary(
        string="Transfer Value",
        compute="_compute_summary",
        currency_field="currency_id",
    )
    currency_id = fields.Many2one(
        "res.currency",
        related="company_id.currency_id",
        readonly=True,
    )
    transaction_count = fields.Integer(compute="_compute_transaction_count")
    source_inventory_count = fields.Integer(compute="_compute_inventory_counts")
    destination_inventory_count = fields.Integer(compute="_compute_inventory_counts")

    _document_company_unique = models.Constraint(
        "UNIQUE(name, company_id)",
        "Inventory Transfer document number must be unique per company.",
    )

    @api.depends("line_ids", "line_ids.quantity", "line_ids.transfer_value")
    def _compute_summary(self):
        for rec in self:
            rec.line_count = len(rec.line_ids)
            rec.total_quantity = sum(rec.line_ids.mapped("quantity"))
            rec.total_transfer_value = sum(rec.line_ids.mapped("transfer_value"))

    def _compute_transaction_count(self):
        Transaction = self.env["fleetone.inventory.transaction"]
        for rec in self:
            rec.transaction_count = Transaction.search_count([
                ("source_model", "=", rec._name),
                ("source_res_id", "=", rec.id),
            ])

    def _compute_inventory_counts(self):
        Master = self.env["fleetone.inventory.master"]
        for rec in self:
            rec.source_inventory_count = (
                Master.search_count([
                    ("company_id", "=", rec.company_id.id),
                    ("location_id", "=", rec.source_location_id.id),
                    ("active", "=", True),
                ])
                if rec.source_location_id
                else 0
            )
            rec.destination_inventory_count = (
                Master.search_count([
                    ("company_id", "=", rec.company_id.id),
                    ("location_id", "=", rec.destination_location_id.id),
                    ("active", "=", True),
                ])
                if rec.destination_location_id
                else 0
            )

    @api.model_create_multi
    def create(self, vals_list):
        trusted = (
            self.env.context.get("_fleetone_transfer_internal_token")
            is _TRANSFER_INTERNAL_TOKEN
        )
        if not trusted and any(vals.get("picking_id") for vals in vals_list):
            raise AccessError(_("Odoo Transfer linkage is controlled by the FleetOne workflow."))
        return super().create(vals_list)

    def write(self, vals):
        trusted = (
            self.env.context.get("_fleetone_transfer_internal_token")
            is _TRANSFER_INTERNAL_TOKEN
        )
        if "picking_id" in vals and not trusted:
            raise AccessError(_("Odoo Transfer linkage is controlled by the FleetOne workflow."))

        business_header = {
            "source_location_id",
            "destination_location_id",
            "external_reference",
        }
        if not trusted and business_header.intersection(vals) and any(
            rec.state != "draft" for rec in self
        ):
            raise AccessError(
                _("Transfer locations and reference are locked after Draft.")
            )
        return super().write(vals)

    @api.constrains(
        "company_id", "source_location_id", "destination_location_id"
    )
    def _check_location_contract(self):
        for rec in self:
            rec._validate_location_contract()

    def _validate_location_contract(self):
        self.ensure_one()
        source = self.source_location_id
        destination = self.destination_location_id
        if not source or not destination:
            return True
        if source == destination:
            raise ValidationError(_("From Location and To Location must be different."))

        for location, label in (
            (source, _("From Location")),
            (destination, _("To Location")),
        ):
            if not location.active:
                raise ValidationError(_("%(label)s must be active.", label=label))
            if location.usage != "internal":
                raise ValidationError(
                    _("%(label)s must be an internal Odoo Stock location.", label=label)
                )
            if not location.fleetone_inventory_enabled:
                raise ValidationError(
                    _("%(label)s must be enabled for FleetOne Inventory.", label=label)
                )
            if location.company_id and location.company_id != self.company_id:
                raise ValidationError(
                    _("%(label)s must belong to the transfer company.", label=label)
                )

        Location = self.env["stock.location"]
        destination_inside_source = bool(
            Location.search_count([
                ("id", "=", destination.id),
                ("id", "child_of", source.id),
            ])
        )
        source_inside_destination = bool(
            Location.search_count([
                ("id", "=", source.id),
                ("id", "child_of", destination.id),
            ])
        )
        if destination_inside_source or source_inside_destination:
            raise ValidationError(
                _(
                    "From and To locations cannot be parent/child of one another. "
                    "FleetOne Inventory Master quantities aggregate child locations."
                )
            )
        return True

    def _check_ready_prerequisites(self):
        super()._check_ready_prerequisites()
        self.ensure_one()
        self._validate_location_contract()
        if not self.line_ids:
            raise ValidationError(_("Add at least one Part before continuing."))

        # Inventory Master is the location-level policy/cost profile. A valid
        # transfer may start from physical Odoo stock before a FleetOne profile
        # has ever been opened manually, so create/attach those canonical
        # profiles before the availability gate. The owner API is idempotent.
        self._prepare_profiles()
        for line in self.line_ids:
            line._validate_business_line(check_available=True)
        return True

    def _warehouse_and_picking_type(self):
        self.ensure_one()
        warehouse = self.source_location_id.warehouse_id
        if not warehouse:
            warehouse = self.env["stock.warehouse"].search(
                [("company_id", "=", self.company_id.id)], limit=1
            )
        picking_type = warehouse.int_type_id if warehouse else False
        if not picking_type:
            picking_type = self.env["stock.picking.type"].search([
                ("code", "=", "internal"),
                ("company_id", "=", self.company_id.id),
            ], limit=1)
        if not picking_type:
            raise UserError(
                _("No Internal Transfer operation type is configured for this company.")
            )
        return warehouse, picking_type

    def _prepare_profiles(self):
        """Attach canonical source/destination Inventory Master profiles.

        This runs at readiness/availability checks and again immediately
        before stock processing so location profiles and cost snapshots are
        current at dispatch time.
        """
        self.ensure_one()
        Master = self.env["fleetone.inventory.master"]
        for line in self.line_ids:
            source_profile = Master.get_or_create_controlled_profile(
                line.part_id,
                self.source_location_id,
                token=_INVENTORY_MASTER_OWNER_TOKEN,
            )
            destination_profile = Master.get_or_create_controlled_profile(
                line.part_id,
                self.destination_location_id,
                token=_INVENTORY_MASTER_OWNER_TOKEN,
            )
            line._internal_write({
                "source_inventory_master_id": source_profile.id,
                "destination_inventory_master_id": destination_profile.id,
                "source_quantity_before": source_profile.quantity_on_hand,
                "source_available_before": source_profile.available_quantity,
                "source_average_cost": source_profile.average_cost,
                "destination_quantity_before": destination_profile.quantity_on_hand,
                "destination_average_cost_before": destination_profile.average_cost,
            })
            line._validate_business_line(check_available=True)
        return True

    def _create_stock_picking(self):
        self.ensure_one()
        _warehouse, picking_type = self._warehouse_and_picking_type()
        Picking = self.env["stock.picking"].with_context(
            _fleetone_transfer_stock_link_token=_TRANSFER_STOCK_LINK_TOKEN
        )
        picking = Picking.create({
            "picking_type_id": picking_type.id,
            "location_id": self.source_location_id.id,
            "location_dest_id": self.destination_location_id.id,
            "origin": self.name,
            "fleetone_inventory_transfer_id": self.id,
        })

        Move = self.env["stock.move"].with_context(
            _fleetone_transfer_stock_link_token=_TRANSFER_STOCK_LINK_TOKEN
        )
        for line in self.line_ids:
            move = Move.create({
                "name": line.part_id.display_name,
                "product_id": line.product_id.id,
                "product_uom_qty": line.quantity,
                "product_uom": line.uom_id.id,
                "price_unit": line.source_average_cost,
                "picking_id": picking.id,
                "location_id": self.source_location_id.id,
                "location_dest_id": self.destination_location_id.id,
                "fleetone_part_id": line.part_id.id,
                "fleetone_inventory_transfer_line_id": line.id,
            })
            line._internal_write({"stock_move_id": move.id})

        self.with_context(
            _fleetone_transfer_internal_token=_TRANSFER_INTERNAL_TOKEN
        ).write({"picking_id": picking.id})
        return picking

    def _has_posted_stock_evidence(self):
        self.ensure_one()
        return bool(self.picking_id and self.picking_id.state == "done")

    def action_check_availability(self):
        self._require_inventory_user()
        for rec in self:
            rec._check_ready_prerequisites()
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Transfer Availability"),
                "message": _("All transfer lines have sufficient unreserved source stock."),
                "type": "success",
                "sticky": False,
            },
        }

    def action_post_transfer(self):
        """Create and validate the Odoo internal picking, then finalize FleetOne evidence."""
        self._require_inventory_user()
        for rec in self:
            if rec.state != "ready":
                raise UserError(_("Only Ready transfers can be posted."))
            if rec.picking_id:
                raise UserError(
                    _("This transfer already has Odoo Stock evidence. Use Sync Stock Result instead.")
                )

            rec._check_ready_prerequisites()
            picking = rec._create_stock_picking()
            picking.action_confirm()
            picking.action_assign()

            # Recheck after reservation. A concurrent transaction may have
            # consumed stock between readiness and reservation.
            for line in rec.line_ids:
                line._validate_reserved_or_available()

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
                raise UserError(_("Only transfers waiting for Odoo Stock can be synchronized."))
            if not rec.picking_id or rec.picking_id.state != "done":
                raise UserError(_("The linked Odoo Internal Transfer is not Done yet."))
            rec._finalize_posting()
        return True

    def _finalize_posting(self):
        """Apply location WAC evidence and append immutable transfer ledger rows."""
        self.ensure_one()
        if not self.picking_id or self.picking_id.state != "done":
            raise UserError(_("Odoo Internal Transfer must be Done before FleetOne posting."))

        existing = self.env["fleetone.inventory.transaction"].search_count([
            ("source_model", "=", self._name),
            ("source_res_id", "=", self.id),
        ])
        if existing:
            if self.state != "posted":
                self._mark_posted()
            return True

        vals_list = []
        for line in self.line_ids:
            move = line.stock_move_id
            if not move or move.state != "done":
                raise UserError(
                    _("Every transfer line must have a completed Odoo Stock Move.")
                )

            actual_qty = move.quantity
            if line.uom_id.compare(actual_qty, line.quantity) != 0:
                raise UserError(
                    _(
                        "Inventory Transfer is all-at-once. The completed quantity for %(part)s "
                        "does not equal the FleetOne transfer quantity.",
                        part=line.part_id.display_name,
                    )
                )

            source_profile = line.source_inventory_master_id
            destination_profile = line.destination_inventory_master_id
            if not source_profile or not destination_profile:
                raise UserError(_("Transfer Inventory Master profiles are missing."))

            source_after = source_profile.quantity_on_hand
            destination_after = destination_profile.quantity_on_hand
            source_before = source_after + actual_qty
            destination_before = destination_after - actual_qty
            if source_after < -0.000001 or destination_before < -0.000001:
                raise ValidationError(
                    _("Completed stock evidence produced an invalid transfer quantity basis.")
                )

            transfer_cost = source_profile.average_cost
            destination_cost_before = destination_profile.average_cost
            if destination_after > 0:
                destination_cost_after = (
                    max(destination_before, 0.0) * destination_cost_before
                    + actual_qty * transfer_cost
                ) / destination_after
            else:
                destination_cost_after = transfer_cost

            # A transfer does not change the source unit cost. It changes the
            # destination location's FleetWise operational weighted average.
            source_profile.apply_controlled_average_cost(
                transfer_cost,
                max(source_after, 0.0),
                token=_INVENTORY_MASTER_OWNER_TOKEN,
            )
            destination_profile.apply_controlled_average_cost(
                destination_cost_after,
                destination_after,
                token=_INVENTORY_MASTER_OWNER_TOKEN,
            )

            line._internal_write({
                "source_quantity_before": source_before,
                "source_quantity_after": source_after,
                "source_average_cost": transfer_cost,
                "destination_quantity_before": max(destination_before, 0.0),
                "destination_quantity_after": destination_after,
                "destination_average_cost_before": destination_cost_before,
                "destination_average_cost_after": destination_cost_after,
                "actual_quantity": actual_qty,
            })

            vals_list.append({
                "company_id": self.company_id.id,
                "transaction_date": self.transaction_date,
                "transaction_type": "transfer",
                "part_id": line.part_id.id,
                "location_from_id": self.source_location_id.id,
                "location_to_id": self.destination_location_id.id,
                "quantity": actual_qty,
                "quantity_before": source_before,
                "quantity_after": source_after,
                "unit_cost": transfer_cost,
                "cost_before": transfer_cost,
                "cost_after": destination_cost_after,
                "picking_id": self.picking_id.id,
                "stock_move_id": move.id,
                "source_model": self._name,
                "source_res_id": self.id,
                "source_reference": self.external_reference or self.name,
                "note": line.note or _("Inventory transfer from %(source)s to %(destination)s") % {
                    "source": self.source_location_id.display_name,
                    "destination": self.destination_location_id.display_name,
                },
            })

        self.env["fleetone.inventory.transaction"].create_from_owner(
            vals_list, _LEDGER_CREATE_TOKEN
        )
        self._mark_posted()
        self.message_post(
            body=_(
                "Inventory transfer posted through Odoo Stock: %(source)s → %(destination)s.",
                source=self.source_location_id.display_name,
                destination=self.destination_location_id.display_name,
            )
        )
        return True

    def action_cancel(self):
        self._require_inventory_manager()
        for rec in self:
            if rec.picking_id and rec.picking_id.state == "done":
                raise UserError(_("A posted Odoo Stock transfer cannot be cancelled."))
            if rec.picking_id and rec.picking_id.state not in ("cancel", "done"):
                rec.picking_id.action_cancel()
        return super().action_cancel()

    def action_reset_to_draft(self):
        self._require_inventory_manager()
        for rec in self:
            if rec.picking_id and rec.picking_id.state not in ("cancel",):
                raise UserError(
                    _("Cancel the linked Odoo Transfer before resetting this document to Draft.")
                )
            if rec.picking_id:
                rec.line_ids._internal_write({"stock_move_id": False})
                rec.with_context(
                    _fleetone_transfer_internal_token=_TRANSFER_INTERNAL_TOKEN
                ).write({"picking_id": False})
        return super().action_reset_to_draft()

    def action_open_picking(self):
        self.ensure_one()
        if not self.picking_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("Odoo Internal Transfer"),
            "res_model": "stock.picking",
            "res_id": self.picking_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_view_transactions(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Inventory Transactions"),
            "res_model": "fleetone.inventory.transaction",
            "view_mode": "list,form",
            "domain": [
                ("source_model", "=", self._name),
                ("source_res_id", "=", self.id),
            ],
        }

    def action_view_source_inventory(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Source Inventory"),
            "res_model": "fleetone.inventory.master",
            "view_mode": "list,form",
            "domain": [
                ("company_id", "=", self.company_id.id),
                ("location_id", "=", self.source_location_id.id),
            ],
            "context": {
                "default_company_id": self.company_id.id,
                "default_location_id": self.source_location_id.id,
            },
        }

    def action_view_destination_inventory(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Destination Inventory"),
            "res_model": "fleetone.inventory.master",
            "view_mode": "list,form",
            "domain": [
                ("company_id", "=", self.company_id.id),
                ("location_id", "=", self.destination_location_id.id),
            ],
            "context": {
                "default_company_id": self.company_id.id,
                "default_location_id": self.destination_location_id.id,
            },
        }

    def action_duplicate_as_draft(self):
        self.ensure_one()
        duplicate = self.copy(default={
            "transaction_date": fields.Datetime.now(),
            "external_reference": False,
        })
        return {
            "type": "ir.actions.act_window",
            "name": _("New Inventory Transfer"),
            "res_model": self._name,
            "res_id": duplicate.id,
            "view_mode": "form",
            "target": "current",
        }

