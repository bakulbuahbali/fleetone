
# -*- coding: utf-8 -*-
"""FleetWise Receive PO evidence on Odoo Stock receipts.

Odoo Stock remains the physical quantity authority. FleetOne captures a
location-level operational weighted-average cost and immutable transaction
evidence only after the Odoo stock move is Done.
"""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from odoo.addons.fleetone_inventory.models.common import _LEDGER_CREATE_TOKEN
from odoo.addons.fleetone_inventory.models.inventory_master import (
    _INVENTORY_MASTER_OWNER_TOKEN,
)

from .common import (
    _PURCHASE_MOVE_EVIDENCE_TOKEN,
    _PURCHASE_RECEIPT_TOKEN,
    require_purchase_user,
)


class StockPicking(models.Model):
    _inherit = "stock.picking"

    fleetone_receipt_freight_amount = fields.Monetary(
        string="FleetOne Receipt Freight",
        currency_field="fleetone_purchase_currency_id",
        default=0.0,
        copy=False,
        help="Receipt-level FleetWise freight evidence. This may replace the PO freight for receipt reporting.",
    )
    fleetone_purchase_currency_id = fields.Many2one(
        "res.currency",
        related="purchase_id.currency_id",
        string="PO Currency",
        readonly=True,
    )
    fleetone_receipt_approver_ids = fields.Many2many(
        "res.users",
        "fleetone_purchase_receipt_approver_rel",
        "picking_id",
        "user_id",
        string="Receipt Approvers",
        copy=False,
        help="Managers recorded as receipt approvers. This is evidence, not a second generic approval engine.",
    )
    fleetone_receipt_approval_note = fields.Text(string="Receipt Approval Note", copy=False)
    fleetone_receipt_finalized = fields.Boolean(
        string="FleetOne Receipt Finalized", readonly=True, copy=False, index=True
    )
    fleetone_receipt_posted_at = fields.Datetime(readonly=True, copy=False)
    fleetone_receipt_posted_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    fleetone_purchase_inventory_transaction_count = fields.Integer(
        compute="_compute_fleetone_purchase_receipt_counts"
    )
    fleetone_is_purchase_receipt = fields.Boolean(
        string="FleetOne Purchase Receipt",
        compute="_compute_fleetone_is_purchase_receipt",
    )

    _fleetone_receipt_freight_nonnegative = models.Constraint(
        "CHECK(fleetone_receipt_freight_amount >= 0)",
        "FleetOne receipt freight cannot be negative.",
    )

    @api.depends(
        "purchase_id",
        "purchase_id.fleetone_purchase_managed",
        "location_id.usage",
        "location_dest_id.usage",
    )
    def _compute_fleetone_is_purchase_receipt(self):
        for picking in self:
            picking.fleetone_is_purchase_receipt = bool(
                picking.purchase_id
                and picking.purchase_id.fleetone_purchase_managed
                and picking.location_id.usage == "supplier"
                and picking.location_dest_id.usage == "internal"
            )

    def _compute_fleetone_purchase_receipt_counts(self):
        Transaction = self.env["fleetone.inventory.transaction"]
        for picking in self:
            picking.fleetone_purchase_inventory_transaction_count = Transaction.search_count(
                [("picking_id", "=", picking.id), ("transaction_type", "=", "purchase")]
            )

    def _is_fleetone_purchase_receipt(self):
        self.ensure_one()
        return bool(
            self.purchase_id
            and self.purchase_id.fleetone_purchase_managed
            and self.location_id.usage == "supplier"
            and self.location_dest_id.usage == "internal"
        )

    @api.model_create_multi
    def create(self, vals_list):
        protected = {
            "fleetone_receipt_finalized",
            "fleetone_receipt_posted_at",
            "fleetone_receipt_posted_by_id",
        }
        trusted = (
            self.env.context.get("_fleetone_purchase_receipt_token")
            is _PURCHASE_RECEIPT_TOKEN
        )
        if not trusted and any(protected.intersection(vals) for vals in vals_list):
            raise AccessError(_("FleetOne receipt posting evidence is backend-controlled."))
        return super().create(vals_list)

    def write(self, vals):
        trusted = (
            self.env.context.get("_fleetone_purchase_receipt_token")
            is _PURCHASE_RECEIPT_TOKEN
        )
        evidence_fields = {
            "fleetone_receipt_finalized",
            "fleetone_receipt_posted_at",
            "fleetone_receipt_posted_by_id",
        }
        if evidence_fields.intersection(vals) and not trusted:
            raise AccessError(_("FleetOne receipt posting evidence is backend-controlled."))

        managed = self.filtered(lambda picking: picking._is_fleetone_purchase_receipt())
        if managed and "fleetone_receipt_freight_amount" in vals and not trusted:
            require_purchase_user(self.env)
            if any(picking.state == "done" for picking in managed):
                raise AccessError(_("Posted FleetOne receipt freight is immutable."))
        if managed and {"fleetone_receipt_approver_ids", "fleetone_receipt_approval_note"}.intersection(vals):
            require_purchase_user(self.env)
            if any(picking.state == "done" for picking in managed):
                raise AccessError(_("Posted FleetOne receipt approval evidence is immutable."))
        return super().write(vals)

    def _fleetone_validate_receipt_contract(self):
        for picking in self:
            if not picking._is_fleetone_purchase_receipt():
                continue
            purchase = picking.purchase_id
            if picking.company_id != purchase.company_id:
                raise ValidationError(_("Receipt and FleetOne Purchase Order must belong to the same company."))
            if picking.location_dest_id != purchase.fleetone_receipt_location_id:
                raise ValidationError(
                    _(
                        "Odoo Receipt destination must match the FleetOne PO Receipt Location. "
                        "Do not reroute an issued FleetOne PO outside its controlled location."
                    )
                )
            purchase._check_fleetone_purchase_contract()
            if purchase.company_id.fleetone_purchase_require_receipt_approver:
                if not picking.fleetone_receipt_approver_ids:
                    raise ValidationError(_("At least one Receipt Approver is required by company policy."))
            for approver in picking.fleetone_receipt_approver_ids:
                if purchase.company_id not in approver.company_ids:
                    raise ValidationError(_("Every Receipt Approver must have access to the Purchase Order company."))
                if not approver.has_group("fleetone_purchase.group_fleetone_purchase_manager"):
                    raise ValidationError(_("Receipt Approvers must be FleetOne Purchase Managers."))

            moves = picking.move_ids.filtered(
                lambda move: move.state != "cancel" and move.purchase_line_id
            )
            if not moves:
                raise ValidationError(_("The FleetOne PO Receipt has no purchasable stock moves."))
            for move in moves:
                move._fleetone_validate_purchase_move_contract()
        return True

    def action_fleetone_check_receipt(self):
        managed = self.filtered(lambda picking: picking._is_fleetone_purchase_receipt())
        require_purchase_user(self.env)
        managed._fleetone_validate_receipt_contract()
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("FleetOne Receive PO"),
                "message": _("Receipt destination, Parts and receipt costs are ready for Odoo Stock validation."),
                "type": "success",
                "sticky": False,
            },
        }

    def action_fleetone_receive_po(self):
        managed = self.filtered(lambda picking: picking._is_fleetone_purchase_receipt())
        require_purchase_user(self.env)
        if not managed:
            raise UserError(_("This action is only for FleetOne Purchase receipts."))
        managed._fleetone_validate_receipt_contract()
        return self.button_validate()

    def button_validate(self):
        managed = self.filtered(lambda picking: picking._is_fleetone_purchase_receipt())
        if managed:
            require_purchase_user(self.env)
            managed._fleetone_validate_receipt_contract()
        result = super().button_validate()
        # Normal path finalizes in _action_done. This fallback covers custom
        # stock flows that return with the picking already Done.
        self.filtered(
            lambda picking: picking._is_fleetone_purchase_receipt()
            and picking.state == "done"
            and not picking.fleetone_receipt_finalized
        )._fleetone_finalize_receipt()
        return result

    def _action_done(self):
        managed = self.filtered(lambda picking: picking._is_fleetone_purchase_receipt())
        if managed:
            require_purchase_user(self.env)
            managed._fleetone_validate_receipt_contract()
            managed._fleetone_prepare_receipt_snapshots()
        result = super()._action_done()
        managed.filtered(lambda picking: picking.state == "done")._fleetone_finalize_receipt()
        return result

    def _fleetone_prepare_receipt_snapshots(self):
        for picking in self:
            if not picking._is_fleetone_purchase_receipt():
                continue
            for move in picking.move_ids.filtered(
                lambda row: row.state not in ("done", "cancel") and row.purchase_line_id
            ):
                move._fleetone_prepare_purchase_snapshot()
        return True

    def _fleetone_finalize_receipt(self):
        Transaction = self.env["fleetone.inventory.transaction"]
        History = self.env["fleetone.vendor.history"].sudo()

        for picking in self:
            if not picking._is_fleetone_purchase_receipt():
                continue
            if picking.fleetone_receipt_finalized:
                # Re-entrant hooks and explicit Sync must never duplicate the
                # immutable ledger, vendor history, or chatter evidence.
                continue
            if picking.state != "done":
                raise UserError(_("The Odoo Receipt must be Done before FleetOne receipt evidence is finalized."))

            moves = picking.move_ids.filtered(
                lambda move: move.state == "done" and move.purchase_line_id
            )
            vals_list = []
            pending_move_evidence = []
            for move in moves:
                if not move.fleetone_purchase_cost_snapshot_taken:
                    # This path supports a controlled Sync after a receipt was
                    # completed outside the normal FleetOne button sequence.
                    raise UserError(
                        _(
                            "Receipt cost snapshot is missing for %(move)s. "
                            "Do not fabricate before-cost evidence after physical stock completion.",
                            move=move.display_name,
                        )
                    )
                if Transaction.search_count(
                    [
                        ("transaction_type", "=", "purchase"),
                        ("stock_move_id", "=", move.id),
                    ],
                    limit=1,
                ):
                    move._fleetone_mark_purchase_ledger_finalized_from_existing()
                    continue

                actual_qty = move.product_uom._compute_quantity(
                    move.quantity,
                    move.fleetone_part_id.uom_id,
                    round=False,
                )
                if actual_qty <= 0:
                    raise ValidationError(_("A FleetOne PO receipt quantity must be greater than zero."))

                master = move.fleetone_purchase_inventory_master_id
                old_qty = move.fleetone_purchase_quantity_before
                old_cost = move.fleetone_purchase_average_cost_before
                unit_cost = move.fleetone_received_unit_cost_company
                new_qty = old_qty + actual_qty
                new_cost = (
                    ((old_qty * old_cost) + (actual_qty * unit_cost)) / new_qty
                    if new_qty
                    else 0.0
                )

                master.apply_controlled_average_cost(
                    new_cost,
                    new_qty,
                    token=_INVENTORY_MASTER_OWNER_TOKEN,
                )

                vals_list.append(
                    {
                        "company_id": picking.company_id.id,
                        "transaction_date": picking.date_done or fields.Datetime.now(),
                        "transaction_type": "purchase",
                        "part_id": move.fleetone_part_id.id,
                        "location_to_id": move.location_dest_id.id,
                        "quantity": actual_qty,
                        "quantity_before": old_qty,
                        "quantity_after": new_qty,
                        "unit_cost": unit_cost,
                        "cost_before": old_cost,
                        "cost_after": new_cost,
                        "vendor_id": picking.purchase_id.fleetone_vendor_id.id,
                        "vehicle_id": picking.purchase_id.fleetone_vehicle_id.id,
                        "picking_id": picking.id,
                        "stock_move_id": move.id,
                        "source_model": "stock.picking",
                        "source_res_id": picking.id,
                        "source_reference": "%s / %s"
                        % (picking.purchase_id.name, picking.name),
                        "note": _(
                            "FleetOne Receive PO. Freight/tax are commercial evidence and are not "
                            "allocated into the operational location weighted-average unit cost."
                        ),
                    }
                )
                pending_move_evidence.append((move, new_qty, new_cost))

            if vals_list:
                Transaction.create_from_owner(vals_list, _LEDGER_CREATE_TOKEN)
            for move, new_qty, new_cost in pending_move_evidence:
                move.with_context(
                    _fleetone_purchase_move_evidence_token=_PURCHASE_MOVE_EVIDENCE_TOKEN
                ).write(
                    {
                        "fleetone_purchase_quantity_after": new_qty,
                        "fleetone_purchase_average_cost_after": new_cost,
                        "fleetone_purchase_ledger_finalized": True,
                    }
                )

            picking.with_context(
                _fleetone_purchase_receipt_token=_PURCHASE_RECEIPT_TOKEN
            ).write(
                {
                    "fleetone_receipt_finalized": True,
                    "fleetone_receipt_posted_at": fields.Datetime.now(),
                    "fleetone_receipt_posted_by_id": self.env.user.id,
                }
            )

            exists = History.search_count(
                [
                    ("vendor_id", "=", picking.purchase_id.fleetone_vendor_id.id),
                    ("event_type", "=", "receipt"),
                    ("source_model", "=", "stock.picking"),
                    ("source_res_id", "=", picking.id),
                ],
                limit=1,
            )
            if not exists:
                History.log_event(
                    vendor=picking.purchase_id.fleetone_vendor_id,
                    event_type="receipt",
                    summary=_("FleetOne Purchase receipt posted"),
                    reference=picking.name,
                    source_model="stock.picking",
                    source_res_id=picking.id,
                    amount_total=0.0,
                    vehicle=picking.purchase_id.fleetone_vehicle_id,
                    responsible=self.env.user,
                    direction="in",
                    company=picking.company_id,
                )
            picking.message_post(
                body=_(
                    "FleetOne Receive PO evidence finalized. Odoo Stock is the physical quantity authority; "
                    "FleetOne Inventory Master weighted-average cost and immutable transaction evidence were synchronized."
                )
            )
        return True

    def action_fleetone_sync_receipt(self):
        require_purchase_user(self.env)
        for picking in self:
            if not picking._is_fleetone_purchase_receipt():
                raise UserError(_("This is not a FleetOne Purchase receipt."))
            if picking.state != "done":
                raise UserError(_("Only a Done Odoo Receipt can be synchronized."))
            if picking.fleetone_receipt_finalized:
                continue
            picking._fleetone_finalize_receipt()
        return True

    def action_open_fleetone_purchase_order(self):
        self.ensure_one()
        if not self.purchase_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Purchase Order"),
            "res_model": "purchase.order",
            "res_id": self.purchase_id.id,
            "view_mode": "form",
        }

    def action_view_fleetone_purchase_transactions(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Purchase Inventory Transactions"),
            "res_model": "fleetone.inventory.transaction",
            "view_mode": "list,form",
            "domain": [
                ("picking_id", "=", self.id),
                ("transaction_type", "=", "purchase"),
            ],
        }

    def action_print_fleetone_receipt(self):
        self.ensure_one()
        return self.env.ref("fleetone_purchase.action_report_fleetone_purchase_receipt").report_action(self)


class StockMove(models.Model):
    _inherit = "stock.move"

    fleetone_purchase_currency_id = fields.Many2one(
        "res.currency",
        related="purchase_line_id.currency_id",
        string="PO Currency",
        readonly=True,
    )
    fleetone_received_unit_cost = fields.Monetary(
        string="Received Unit Cost",
        currency_field="fleetone_purchase_currency_id",
        default=0.0,
        copy=False,
        help="Actual receipt unit cost in PO currency. FleetWise permits receipt cost to differ from the issued PO.",
    )
    fleetone_received_cost_initialized = fields.Boolean(readonly=True, copy=False)
    fleetone_received_unit_cost_company = fields.Float(
        string="Received Unit Cost (Company Currency)",
        digits="Product Price",
        readonly=True,
        copy=False,
    )
    fleetone_purchase_inventory_master_id = fields.Many2one(
        "fleetone.inventory.master",
        string="Purchase Inventory Profile",
        readonly=True,
        copy=False,
        ondelete="restrict",
    )
    fleetone_purchase_quantity_before = fields.Float(
        digits="Product Unit", readonly=True, copy=False
    )
    fleetone_purchase_average_cost_before = fields.Float(
        digits="Product Price", readonly=True, copy=False
    )
    fleetone_purchase_quantity_after = fields.Float(
        digits="Product Unit", readonly=True, copy=False
    )
    fleetone_purchase_average_cost_after = fields.Float(
        digits="Product Price", readonly=True, copy=False
    )
    fleetone_purchase_cost_snapshot_taken = fields.Boolean(readonly=True, copy=False)
    fleetone_purchase_ledger_finalized = fields.Boolean(readonly=True, copy=False)

    _fleetone_received_unit_cost_nonnegative = models.Constraint(
        "CHECK(fleetone_received_unit_cost >= 0)",
        "FleetOne received unit cost cannot be negative.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        evidence = {
            "fleetone_received_cost_initialized",
            "fleetone_received_unit_cost_company",
            "fleetone_purchase_inventory_master_id",
            "fleetone_purchase_quantity_before",
            "fleetone_purchase_average_cost_before",
            "fleetone_purchase_quantity_after",
            "fleetone_purchase_average_cost_after",
            "fleetone_purchase_cost_snapshot_taken",
            "fleetone_purchase_ledger_finalized",
        }
        trusted = (
            self.env.context.get("_fleetone_purchase_move_evidence_token")
            is _PURCHASE_MOVE_EVIDENCE_TOKEN
        )
        if not trusted and any(evidence.intersection(vals) for vals in vals_list):
            raise AccessError(_("FleetOne purchase move evidence is backend-controlled."))
        moves = super().create(vals_list)
        moves._fleetone_prepare_purchase_defaults()
        return moves

    def write(self, vals):
        trusted = (
            self.env.context.get("_fleetone_purchase_move_evidence_token")
            is _PURCHASE_MOVE_EVIDENCE_TOKEN
        )
        evidence = {
            "fleetone_received_cost_initialized",
            "fleetone_received_unit_cost_company",
            "fleetone_purchase_inventory_master_id",
            "fleetone_purchase_quantity_before",
            "fleetone_purchase_average_cost_before",
            "fleetone_purchase_quantity_after",
            "fleetone_purchase_average_cost_after",
            "fleetone_purchase_cost_snapshot_taken",
            "fleetone_purchase_ledger_finalized",
        }
        if evidence.intersection(vals) and not trusted:
            raise AccessError(_("FleetOne purchase cost/ledger evidence is backend-controlled."))

        managed = self.filtered(
            lambda move: move.purchase_line_id
            and move.purchase_line_id.order_id.fleetone_purchase_managed
        )
        if managed and "fleetone_received_unit_cost" in vals and not trusted:
            require_purchase_user(self.env)
            if any(move.state == "done" for move in managed):
                raise AccessError(_("Received unit cost is immutable after the Stock Move is Done."))
        return super().write(vals)

    def _fleetone_prepare_purchase_defaults(self):
        for move in self:
            line = move.purchase_line_id
            if not line or not line.order_id.fleetone_purchase_managed:
                continue
            values = {}
            if line.fleetone_part_id and move.fleetone_part_id != line.fleetone_part_id:
                values["fleetone_part_id"] = line.fleetone_part_id.id
            if not move.fleetone_received_cost_initialized:
                values.update(
                    {
                        # Odoo 19 exposes the net purchase unit price as
                        # price_unit_discounted.  Receipt cost evidence and the
                        # FleetWise operational weighted-average must start from
                        # that net value, not the pre-discount catalogue price.
                        "fleetone_received_unit_cost": max(line.price_unit_discounted, 0.0),
                        "fleetone_received_cost_initialized": True,
                    }
                )
            if values:
                move.with_context(
                    _fleetone_purchase_move_evidence_token=_PURCHASE_MOVE_EVIDENCE_TOKEN
                ).write(values)
        return True

    def _fleetone_validate_purchase_move_contract(self):
        self.ensure_one()
        line = self.purchase_line_id
        if not line or not line.order_id.fleetone_purchase_managed:
            return True
        part = self.fleetone_part_id or line.fleetone_part_id
        if not part:
            raise ValidationError(_("FleetOne Part is missing from a Purchase receipt move."))
        if part != line.fleetone_part_id or part.product_id != self.product_id:
            raise ValidationError(_("Purchase line, FleetOne Part and Stock Move product do not match."))
        if self.location_dest_id != line.order_id.fleetone_receipt_location_id:
            raise ValidationError(_("FleetOne Purchase Stock Move destination does not match the PO location."))
        if self.fleetone_received_unit_cost < 0:
            raise ValidationError(_("Received unit cost cannot be negative."))
        return True

    def _fleetone_prepare_purchase_snapshot(self):
        self.ensure_one()
        self._fleetone_prepare_purchase_defaults()
        self._fleetone_validate_purchase_move_contract()
        if self.fleetone_purchase_cost_snapshot_taken:
            return True

        order = self.purchase_line_id.order_id
        part = self.fleetone_part_id
        master = self.env["fleetone.inventory.master"].get_or_create_controlled_profile(
            part,
            self.location_dest_id,
            preferred_vendor=order.fleetone_vendor_id,
            token=_INVENTORY_MASTER_OWNER_TOKEN,
        )

        receipt_date = (
            self.picking_id.scheduled_date
            or order.date_order
            or fields.Datetime.now()
        )
        currency = order.currency_id or order.company_id.currency_id
        company_currency = order.company_id.currency_id
        unit_cost_company = currency._convert(
            self.fleetone_received_unit_cost,
            company_currency,
            order.company_id,
            fields.Date.to_date(receipt_date),
        )

        self.with_context(
            _fleetone_purchase_move_evidence_token=_PURCHASE_MOVE_EVIDENCE_TOKEN
        ).write(
            {
                "fleetone_purchase_inventory_master_id": master.id,
                "fleetone_purchase_quantity_before": master.quantity_on_hand,
                "fleetone_purchase_average_cost_before": master.average_cost,
                "fleetone_received_unit_cost_company": unit_cost_company,
                "fleetone_purchase_cost_snapshot_taken": True,
            }
        )
        return True

    def _fleetone_mark_purchase_ledger_finalized_from_existing(self):
        for move in self:
            if not move.fleetone_purchase_ledger_finalized:
                move.with_context(
                    _fleetone_purchase_move_evidence_token=_PURCHASE_MOVE_EVIDENCE_TOKEN
                ).write({"fleetone_purchase_ledger_finalized": True})
        return True

    def action_open_fleetone_purchase_part(self):
        self.ensure_one()
        if not self.fleetone_part_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Part"),
            "res_model": "fleetone.part",
            "res_id": self.fleetone_part_id.id,
            "view_mode": "form",
        }

    def action_open_fleetone_purchase_inventory_profile(self):
        self.ensure_one()
        if not self.fleetone_purchase_inventory_master_id:
            raise UserError(_("No purchase Inventory Master snapshot exists yet."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Inventory Master"),
            "res_model": "fleetone.inventory.master",
            "res_id": self.fleetone_purchase_inventory_master_id.id,
            "view_mode": "form",
        }

