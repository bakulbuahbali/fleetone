
# -*- coding: utf-8 -*-
"""FleetWise purchase-order contract on top of Odoo's authoritative purchase.order.

FleetOne does not create a parallel PO engine.  Odoo Purchase owns RFQ/approval,
commercial totals, vendor bills and stock receipt generation.  These fields and
actions add the FleetWise location/vendor/issue/receipt semantics required by
FleetOne while preserving Odoo's transaction authority.
"""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    _PURCHASE_INTERNAL_WRITE_TOKEN,
    _PURCHASE_SHORT_CLOSE_TOKEN,
    require_company_access,
    require_purchase_manager,
    require_purchase_user,
    require_purchase_viewer,
)


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    # Thin, explicit wrappers keep this extension easy to maintain manually and
    # avoid turning a generic access helper into a second business superclass.
    def _require_fleetone_purchase_viewer(self):
        require_purchase_viewer(self.env)

    def _require_fleetone_purchase_user(self):
        require_purchase_user(self.env)

    def _require_fleetone_purchase_manager(self):
        require_purchase_manager(self.env)

    def _require_record_company_access(self, company):
        return require_company_access(self.env, company)

    fleetone_purchase_managed = fields.Boolean(
        string="FleetOne Purchase",
        default=False,
        copy=False,
        index=True,
        help="Marks this standard Odoo purchase order as governed by the FleetOne Purchase workflow.",
    )
    fleetone_vendor_id = fields.Many2one(
        "fleetone.vendor",
        string="FleetOne Vendor",
        ondelete="restrict",
        check_company=True,
        index=True,
        domain="[('company_id', '=', company_id), ('active', '=', True), ('is_parts_supplier', '=', True)]",
    )
    fleetone_receipt_location_id = fields.Many2one(
        "stock.location",
        string="FleetOne Receipt Location",
        ondelete="restrict",
        check_company=True,
        index=True,
        domain="[('usage', '=', 'internal'), ('fleetone_inventory_enabled', '=', True)]",
        help="FleetOne-enabled internal location where PO receipts are physically received.",
    )
    fleetone_vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Unit / Vehicle",
        ondelete="set null",
        check_company=True,
        index=True,
        help="Optional predecessor-safe Unit context. Repair/PM/Tire ownership remains in their later addons.",
    )
    fleetone_purchase_source = fields.Selection(
        [
            ("manual", "Manual Purchase"),
            ("low_stock", "Automated Low Stock"),
        ],
        string="FleetOne Source",
        default="manual",
        required=True,
        copy=False,
        index=True,
    )
    fleetone_internal_note = fields.Text(
        string="FleetOne Internal Purchase Note",
        help="Internal purchasing note that is not printed as vendor Terms and Conditions.",
    )
    fleetone_freight_amount = fields.Monetary(
        string="PO Freight",
        currency_field="currency_id",
        default=0.0,
        tracking=True,
        help="FleetWise PO freight evidence. A receipt may capture a replacement freight amount.",
    )
    fleetone_tax_rate_snapshot = fields.Float(
        string="Vendor Tax Snapshot (%)",
        digits=(16, 6),
        default=0.0,
        copy=False,
        readonly=True,
        help="Vendor tax-rate snapshot at FleetOne PO preparation/issue. Odoo account.tax remains authoritative.",
    )
    fleetone_issued_at = fields.Datetime(string="Issued At", readonly=True, copy=False)
    fleetone_issued_by_id = fields.Many2one(
        "res.users", string="Issued By", readonly=True, copy=False
    )
    fleetone_remaining_closed = fields.Boolean(
        string="Remaining Quantity Closed",
        readonly=True,
        copy=False,
        help="Manager evidence that unreceived quantity will not be received. Ordered PO quantities remain immutable.",
    )
    fleetone_remaining_close_reason = fields.Text(
        string="Remaining Close Reason", readonly=True, copy=False
    )
    fleetone_remaining_closed_at = fields.Datetime(readonly=True, copy=False)
    fleetone_remaining_closed_by_id = fields.Many2one(
        "res.users", readonly=True, copy=False
    )

    fleetone_lifecycle_state = fields.Selection(
        [
            ("draft", "Draft"),
            ("approval", "Awaiting Approval"),
            ("issued", "Issued"),
            ("partial", "Partially Received"),
            ("closed", "Closed"),
            ("cancelled", "Cancelled"),
        ],
        string="FleetOne Status",
        compute="_compute_fleetone_purchase_metrics",
        store=True,
        index=True,
    )
    fleetone_total_ordered_qty = fields.Float(
        string="Ordered Qty",
        compute="_compute_fleetone_purchase_metrics",
        store=True,
        digits="Product Unit",
    )
    fleetone_total_received_qty = fields.Float(
        string="Received Qty",
        compute="_compute_fleetone_purchase_metrics",
        store=True,
        digits="Product Unit",
    )
    fleetone_total_open_qty = fields.Float(
        string="Open Qty",
        compute="_compute_fleetone_purchase_metrics",
        store=True,
        digits="Product Unit",
    )
    fleetone_total_with_freight = fields.Monetary(
        string="FleetOne Total incl. Freight",
        currency_field="currency_id",
        compute="_compute_fleetone_total_with_freight",
        store=True,
        help=(
            "Operational commercial total: Odoo taxed Purchase Order total plus FleetOne PO freight. "
            "This display field does not create or post accounting entries."
        ),
    )
    fleetone_receipt_count = fields.Integer(compute="_compute_fleetone_counts")
    fleetone_inventory_transaction_count = fields.Integer(compute="_compute_fleetone_counts")
    fleetone_vendor_history_count = fields.Integer(compute="_compute_fleetone_counts")

    _fleetone_freight_nonnegative = models.Constraint(
        "CHECK(fleetone_freight_amount >= 0)",
        "FleetOne PO freight cannot be negative.",
    )
    _fleetone_tax_snapshot_nonnegative = models.Constraint(
        "CHECK(fleetone_tax_rate_snapshot >= 0)",
        "FleetOne vendor tax snapshot cannot be negative.",
    )

    # -------------------------------------------------------------------------
    # Compute / onchange
    # -------------------------------------------------------------------------
    @api.depends(
        "state",
        "fleetone_purchase_managed",
        "fleetone_remaining_closed",
        "order_line.product_qty",
        "order_line.qty_received",
        "order_line.fleetone_short_closed_qty",
        "order_line.display_type",
    )
    def _compute_fleetone_purchase_metrics(self):
        for order in self:
            lines = order.order_line.filtered(lambda line: not line.display_type)
            ordered = sum(lines.mapped("product_qty"))
            received = sum(lines.mapped("qty_received"))
            short_closed = sum(lines.mapped("fleetone_short_closed_qty"))
            open_qty = max(ordered - received - short_closed, 0.0)

            order.fleetone_total_ordered_qty = ordered
            order.fleetone_total_received_qty = received
            order.fleetone_total_open_qty = open_qty

            if not order.fleetone_purchase_managed:
                order.fleetone_lifecycle_state = "cancelled" if order.state == "cancel" else "draft"
            elif order.state == "cancel":
                order.fleetone_lifecycle_state = "cancelled"
            elif order.state in ("draft", "sent"):
                order.fleetone_lifecycle_state = "draft"
            elif order.state == "to approve":
                order.fleetone_lifecycle_state = "approval"
            elif open_qty <= 0 and order.state == "purchase":
                order.fleetone_lifecycle_state = "closed"
            elif received > 0 and order.state == "purchase":
                order.fleetone_lifecycle_state = "partial"
            else:
                order.fleetone_lifecycle_state = "issued"

    @api.depends("amount_total", "fleetone_freight_amount")
    def _compute_fleetone_total_with_freight(self):
        for order in self:
            order.fleetone_total_with_freight = (order.amount_total or 0.0) + (
                order.fleetone_freight_amount or 0.0
            )

    def _compute_fleetone_counts(self):
        Transaction = self.env["fleetone.inventory.transaction"]
        History = self.env["fleetone.vendor.history"]
        for order in self:
            pickings = order.picking_ids if "picking_ids" in order._fields else self.env["stock.picking"]
            order.fleetone_receipt_count = len(pickings)
            order.fleetone_inventory_transaction_count = Transaction.search_count(
                [("picking_id", "in", pickings.ids)]
            ) if pickings else 0

            history_domain = [
                ("vendor_id", "=", order.fleetone_vendor_id.id),
                ("source_model", "in", ("purchase.order", "stock.picking")),
            ]
            history = History.search(history_domain) if order.fleetone_vendor_id else History.browse()
            relevant_res_ids = {order.id} | set(pickings.ids)
            order.fleetone_vendor_history_count = len(
                history.filtered(lambda row: row.source_res_id in relevant_res_ids)
            )

    @api.model
    def default_get(self, field_names):
        values = super().default_get(field_names)
        if self.env.context.get("fleetone_purchase_entry"):
            values["fleetone_purchase_managed"] = True
            if (
                "fleetone_receipt_location_id" in field_names
                and self.env.company.fleetone_purchase_default_location_id
            ):
                values["fleetone_receipt_location_id"] = (
                    self.env.company.fleetone_purchase_default_location_id.id
                )
        return values

    @api.onchange("fleetone_vendor_id")
    def _onchange_fleetone_vendor_id(self):
        for order in self:
            vendor = order.fleetone_vendor_id
            if not vendor:
                continue
            order.partner_id = vendor.partner_id
            order.payment_term_id = vendor.account_payment_term_id
            order.fleetone_tax_rate_snapshot = vendor.tax_rate or 0.0
            if vendor.purchase_notes and not order.note:
                order.note = vendor.purchase_notes

    @api.onchange("fleetone_receipt_location_id")
    def _onchange_fleetone_receipt_location_id(self):
        for order in self:
            if order.fleetone_receipt_location_id:
                order._fleetone_apply_picking_type_for_location()

    # -------------------------------------------------------------------------
    # CRUD protection
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        trusted = (
            self.env.context.get("_fleetone_purchase_internal_write_token")
            is _PURCHASE_INTERNAL_WRITE_TOKEN
        )
        normalized = []
        for original_vals in vals_list:
            vals = dict(original_vals)
            if vals.get("fleetone_purchase_managed"):
                if not trusted:
                    self._require_fleetone_purchase_user()
                if vals.get("state", "draft") not in ("draft",):
                    raise AccessError(_("FleetOne purchase orders must be created as Draft RFQs."))

                vendor = self.env["fleetone.vendor"].browse(vals.get("fleetone_vendor_id")).exists()
                if vendor:
                    vals["partner_id"] = vendor.partner_id.id
                    vals.setdefault("payment_term_id", vendor.account_payment_term_id.id or False)
                    vals.setdefault("fleetone_tax_rate_snapshot", vendor.tax_rate or 0.0)
            normalized.append(vals)
        orders = super().create(normalized)
        for order in orders.filtered("fleetone_purchase_managed"):
            order._check_fleetone_draft_coherence()
            order._fleetone_apply_picking_type_for_location()
        return orders

    def write(self, vals):
        trusted = (
            self.env.context.get("_fleetone_purchase_internal_write_token")
            is _PURCHASE_INTERNAL_WRITE_TOKEN
        )
        short_close_trusted = (
            self.env.context.get("_fleetone_purchase_short_close_token")
            is _PURCHASE_SHORT_CLOSE_TOKEN
        )
        managed = self.filtered("fleetone_purchase_managed")
        becoming_managed = self.filtered(
            lambda order: not order.fleetone_purchase_managed
        ) if vals.get("fleetone_purchase_managed") is True else self.browse()

        if becoming_managed and not trusted:
            becoming_managed._require_fleetone_purchase_user()
            if any(order.state not in ("draft", "sent") for order in becoming_managed):
                raise AccessError(
                    _("Only Draft/RFQ Odoo Purchase Orders may enter FleetOne governance.")
                )

        if managed and not trusted:
            if "state" in vals:
                raise AccessError(
                    _("FleetOne PO state may only change through controlled Purchase actions.")
                )
            if "fleetone_purchase_managed" in vals and vals.get("fleetone_purchase_managed") is False:
                if any(order.state not in ("draft", "cancel") for order in managed):
                    raise AccessError(_("An issued FleetOne PO cannot leave FleetOne governance."))

            issued_protected = {
                # FleetWise treats an issued PO as a frozen commercial promise.
                # Keep operational acknowledgement/reminder fields outside this
                # set, but protect every field that changes supplier, route,
                # price context, ordered content, or printable commitment.
                "company_id",
                "partner_id",
                "partner_ref",
                "date_order",
                "currency_id",
                "payment_term_id",
                "fiscal_position_id",
                "picking_type_id",
                "dest_address_id",
                "incoterm_id",
                "incoterm_location",
                "user_id",
                "origin",
                "note",
                "order_line",
                "fleetone_vendor_id",
                "fleetone_receipt_location_id",
                "fleetone_vehicle_id",
                "fleetone_purchase_source",
                "fleetone_internal_note",
                "fleetone_freight_amount",
            }
            if issued_protected.intersection(vals):
                # Standard Odoo Purchase ACLs are intentionally still present
                # because purchase.order is canonical.  Method-level FleetOne
                # authorization prevents a generic Odoo Purchase User from
                # editing a FleetOne-governed commercial document.
                managed._require_fleetone_purchase_user()
                blocked = managed.filtered(lambda order: order.state == "purchase")
                if blocked:
                    raise AccessError(
                        _(
                            "Issued FleetOne Purchase Orders are immutable. "
                            "Receipt quantities and receipt costs are captured on the Odoo Receipt."
                        )
                    )

            evidence_fields = {
                "fleetone_issued_at",
                "fleetone_issued_by_id",
                "fleetone_tax_rate_snapshot",
                "fleetone_remaining_closed",
                "fleetone_remaining_close_reason",
                "fleetone_remaining_closed_at",
                "fleetone_remaining_closed_by_id",
            }
            if evidence_fields.intersection(vals) and not short_close_trusted:
                raise AccessError(_("FleetOne purchase evidence is controlled by backend workflow actions."))

        vals = dict(vals)
        managed_after = managed | becoming_managed
        if managed_after and vals.get("fleetone_vendor_id") and not trusted:
            managed_after._require_fleetone_purchase_user()
            vendor = self.env["fleetone.vendor"].browse(vals["fleetone_vendor_id"]).exists()
            if vendor:
                vals["partner_id"] = vendor.partner_id.id
                vals.setdefault("payment_term_id", vendor.account_payment_term_id.id or False)
                vals.setdefault("fleetone_tax_rate_snapshot", vendor.tax_rate or 0.0)

        result = super().write(vals)
        if "fleetone_receipt_location_id" in vals:
            self.filtered("fleetone_purchase_managed")._fleetone_apply_picking_type_for_location()
        if not trusted:
            for order in self.filtered("fleetone_purchase_managed"):
                order._check_fleetone_draft_coherence()
        return result

    def unlink(self):
        """Keep managed FleetOne documents auditable even if Odoo ACLs are broader."""
        managed = self.filtered("fleetone_purchase_managed")
        if managed:
            managed._require_fleetone_purchase_manager()
            blocked = managed.filtered(lambda order: order.state not in ("draft", "cancel"))
            if blocked:
                raise AccessError(
                    _("Issued/approval FleetOne Purchase Orders cannot be deleted; preserve the audit trail.")
                )
        return super().unlink()

    # -------------------------------------------------------------------------
    # Contract validation / Odoo Stock routing
    # -------------------------------------------------------------------------
    def _check_fleetone_draft_coherence(self):
        """Validate relationships that must stay coherent even while a Draft is incomplete.

        Drafts are intentionally allowed to be saved before vendor/location/lines are
        complete.  Full FleetWise readiness is enforced only by Check/Issue/Approve.
        """
        for order in self:
            if not order.fleetone_purchase_managed:
                continue
            order._require_record_company_access(order.company_id)
            vendor = order.fleetone_vendor_id
            if vendor:
                if not vendor.active or not vendor.is_parts_supplier:
                    raise ValidationError(_("FleetOne Vendor must be an active Parts Supplier."))
                if vendor.company_id != order.company_id:
                    raise ValidationError(_("FleetOne Vendor and Purchase Order must belong to the same company."))
                if order.partner_id and order.partner_id != vendor.partner_id:
                    raise ValidationError(_("Odoo Vendor must match the selected FleetOne Vendor."))
            location = order.fleetone_receipt_location_id
            if location:
                if not location.active:
                    raise ValidationError(_("FleetOne Receipt Location must be active."))
                if location.usage != "internal" or not location.fleetone_inventory_enabled:
                    raise ValidationError(_("FleetOne Receipt Location must be an enabled internal inventory location."))
                if location.company_id and location.company_id != order.company_id:
                    raise ValidationError(_("Receipt Location and Purchase Order must belong to the same company."))
            if order.fleetone_vehicle_id and order.fleetone_vehicle_id.company_id != order.company_id:
                raise ValidationError(_("Unit / Vehicle and Purchase Order must belong to the same company."))
        return True

    def _check_fleetone_purchase_contract(self):
        for order in self:
            if not order.fleetone_purchase_managed:
                continue
            order._check_fleetone_draft_coherence()

            vendor = order.fleetone_vendor_id
            if not vendor or not vendor.active or not vendor.is_parts_supplier:
                raise ValidationError(_("Select an active FleetOne Parts Supplier."))
            if vendor.company_id != order.company_id:
                raise ValidationError(_("FleetOne Vendor and Purchase Order must belong to the same company."))
            if order.partner_id != vendor.partner_id:
                raise ValidationError(_("Odoo Vendor must match the selected FleetOne Vendor."))

            location = order.fleetone_receipt_location_id
            if not location:
                raise ValidationError(_("Select a FleetOne Receipt Location."))
            if location.usage != "internal" or not location.fleetone_inventory_enabled:
                raise ValidationError(
                    _("The FleetOne Receipt Location must be an enabled internal inventory location.")
                )
            if location.company_id and location.company_id != order.company_id:
                raise ValidationError(_("Receipt Location and Purchase Order must belong to the same company."))

            lines = order.order_line.filtered(lambda line: not line.display_type)
            if not lines:
                raise ValidationError(_("Add at least one Part to the Purchase Order."))
            part_ids = []
            for line in lines:
                line._check_fleetone_line_contract()
                if line.fleetone_part_id.id in part_ids:
                    raise ValidationError(
                        _("Each FleetOne Part may appear only once on a FleetOne Purchase Order.")
                    )
                part_ids.append(line.fleetone_part_id.id)
        return True

    def _fleetone_apply_picking_type_for_location(self):
        for order in self:
            location = order.fleetone_receipt_location_id
            if not order.fleetone_purchase_managed or not location:
                continue
            warehouse = location.warehouse_id
            picking_type = warehouse.in_type_id if warehouse else self.env["stock.picking.type"]
            if not picking_type:
                picking_type = self.env["stock.picking.type"].search(
                    [
                        ("code", "=", "incoming"),
                        ("company_id", "=", order.company_id.id),
                    ],
                    limit=1,
                )
            if not picking_type:
                raise ValidationError(
                    _("No incoming Odoo Picking Type is configured for the selected FleetOne location/company.")
                )
            if order.picking_type_id != picking_type:
                # Direct assignment is safe for both onchange NewId records and
                # saved Draft records. Issued records cannot change location.
                order.picking_type_id = picking_type
        return True

    def _get_destination_location(self):
        self.ensure_one()
        if self.fleetone_purchase_managed and self.fleetone_receipt_location_id:
            return self.fleetone_receipt_location_id.id
        return super()._get_destination_location()

    def _get_final_location_record(self):
        self.ensure_one()
        if self.fleetone_purchase_managed and self.fleetone_receipt_location_id:
            return self.fleetone_receipt_location_id
        return super()._get_final_location_record()

    # -------------------------------------------------------------------------
    # Workflow
    # -------------------------------------------------------------------------
    def action_fleetone_check(self):
        self._require_fleetone_purchase_user()
        for order in self:
            order._check_fleetone_purchase_contract()
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("FleetOne Purchase"),
                "message": _("Vendor, receipt location and Part lines are ready for issue."),
                "type": "success",
                "sticky": False,
            },
        }

    def action_fleetone_issue_po(self):
        self._require_fleetone_purchase_user()
        for order in self:
            if not order.fleetone_purchase_managed:
                raise UserError(_("This action is only for FleetOne Purchase Orders."))
            if order.state not in ("draft", "sent"):
                raise UserError(_("Only Draft/RFQ FleetOne Purchase Orders can be issued."))
            order._check_fleetone_purchase_contract()
        result = self.button_confirm()
        if any(order.state == "to approve" for order in self):
            return {
                "type": "ir.actions.client",
                "tag": "display_notification",
                "params": {
                    "title": _("Approval Required"),
                    "message": _("The Purchase Order is waiting for manager approval."),
                    "type": "warning",
                    "sticky": False,
                },
            }
        return result

    def action_fleetone_approve_issue(self):
        self._require_fleetone_purchase_manager()
        orders = self.filtered(lambda order: order.state == "to approve")
        if not orders:
            raise UserError(_("Select a FleetOne Purchase Order waiting for approval."))
        orders._check_fleetone_purchase_contract()
        return orders.button_approve()

    def button_confirm(self):
        managed = self.filtered("fleetone_purchase_managed")
        if managed:
            managed._require_fleetone_purchase_user()
            managed._check_fleetone_purchase_contract()
        result = super(
            PurchaseOrder,
            self.with_context(
                _fleetone_purchase_internal_write_token=_PURCHASE_INTERNAL_WRITE_TOKEN
            ),
        ).button_confirm()
        self.filtered(lambda order: order.fleetone_purchase_managed and order.state == "purchase")._fleetone_mark_issued()
        return result

    def button_approve(self, force=False):
        managed = self.filtered("fleetone_purchase_managed")
        if managed:
            # Odoo's one-step confirmation calls button_approve() internally
            # while the PO is still Draft/Sent.  That path remains available to
            # a FleetOne Purchase User when Odoo's own approval policy allows
            # it.  A PO already waiting in "To Approve" is an explicit manager
            # approval and therefore requires the dedicated FleetOne Manager.
            waiting_approval = managed.filtered(lambda order: order.state == "to approve")
            if waiting_approval:
                waiting_approval._require_fleetone_purchase_manager()
            one_step = managed - waiting_approval
            if one_step:
                one_step._require_fleetone_purchase_user()
            managed._check_fleetone_purchase_contract()
        result = super(
            PurchaseOrder,
            self.with_context(
                _fleetone_purchase_internal_write_token=_PURCHASE_INTERNAL_WRITE_TOKEN
            ),
        ).button_approve(force=force)
        self.filtered(
            lambda order: order.fleetone_purchase_managed and order.state == "purchase"
        )._fleetone_mark_issued()
        return result

    def button_draft(self):
        managed = self.filtered("fleetone_purchase_managed")
        blocked = managed.filtered(lambda order: order.state == "purchase")
        if blocked:
            raise UserError(_("An issued FleetOne Purchase Order cannot be reset to Draft."))

        waiting_approval = managed.filtered(lambda order: order.state == "to approve")
        if waiting_approval:
            waiting_approval._require_fleetone_purchase_manager()
        other_managed = managed - waiting_approval
        if other_managed:
            other_managed._require_fleetone_purchase_user()

        return super(
            PurchaseOrder,
            self.with_context(
                _fleetone_purchase_internal_write_token=_PURCHASE_INTERNAL_WRITE_TOKEN
            ),
        ).button_draft()

    def button_cancel(self):
        managed = self.filtered("fleetone_purchase_managed")
        if managed:
            managed._require_fleetone_purchase_user()
        blocked = managed.filtered(lambda order: order.state == "purchase")
        if blocked:
            raise UserError(
                _("An issued FleetOne Purchase Order is immutable. Use Close Remaining for unreceived balance.")
            )
        return super(
            PurchaseOrder,
            self.with_context(
                _fleetone_purchase_internal_write_token=_PURCHASE_INTERNAL_WRITE_TOKEN
            ),
        ).button_cancel()

    def _fleetone_mark_issued(self):
        for order in self:
            if order.state != "purchase":
                continue

            # This method can be reached twice during Odoo's one-step flow:
            # button_confirm() dispatches to button_approve(), then returns to
            # our button_confirm() override.  Evidence and chatter must remain
            # idempotent even when both hooks run in the same transaction.
            newly_issued = not bool(order.fleetone_issued_at)
            if newly_issued:
                order.with_context(
                    _fleetone_purchase_internal_write_token=_PURCHASE_INTERNAL_WRITE_TOKEN
                ).write(
                    {
                        "fleetone_issued_at": fields.Datetime.now(),
                        "fleetone_issued_by_id": self.env.user.id,
                        "fleetone_tax_rate_snapshot": order.fleetone_vendor_id.tax_rate or 0.0,
                    }
                )

            History = self.env["fleetone.vendor.history"].sudo()
            exists = History.search_count(
                [
                    ("vendor_id", "=", order.fleetone_vendor_id.id),
                    ("event_type", "=", "purchase"),
                    ("source_model", "=", order._name),
                    ("source_res_id", "=", order.id),
                ],
                limit=1,
            )
            if not exists:
                History.log_event(
                    vendor=order.fleetone_vendor_id,
                    event_type="purchase",
                    summary=_("FleetOne Purchase Order issued"),
                    reference=order.name,
                    source_model=order._name,
                    source_res_id=order.id,
                    amount_total=order.amount_total,
                    vehicle=order.fleetone_vehicle_id,
                    responsible=self.env.user,
                    direction="out",
                    company=order.company_id,
                )
            order._fleetone_prepare_open_receipts()
            if newly_issued:
                order.message_post(
                    body=_(
                        "FleetOne Purchase Order issued. Issuing the PO does not update inventory; "
                        "inventory changes only when the Odoo Receipt is completed."
                    )
                )
        return True

    def _fleetone_prepare_open_receipts(self):
        for order in self:
            for picking in order.picking_ids.filtered(lambda rec: rec.state not in ("done", "cancel")):
                if not picking.fleetone_receipt_freight_amount:
                    picking.fleetone_receipt_freight_amount = order.fleetone_freight_amount
                picking.move_ids._fleetone_prepare_purchase_defaults()
        return True

    def action_open_close_remaining_wizard(self):
        self.ensure_one()
        self._require_fleetone_purchase_manager()
        if self.state != "purchase" or self.fleetone_total_open_qty <= 0:
            raise UserError(_("This Purchase Order has no open quantity to close."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Close Remaining PO Quantity"),
            "res_model": "fleetone.purchase.close.remaining.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_purchase_order_id": self.id},
        }

    def _fleetone_close_remaining(self, reason):
        self.ensure_one()
        self._require_fleetone_purchase_manager()
        if self.state != "purchase":
            raise UserError(_("Only an issued FleetOne Purchase Order can close remaining quantity."))
        if not reason or not reason.strip():
            raise ValidationError(_("A reason is required to close remaining quantity."))

        open_pickings = self.picking_ids.filtered(lambda rec: rec.state not in ("done", "cancel"))
        if open_pickings:
            open_pickings.action_cancel()

        for line in self.order_line.filtered(lambda row: not row.display_type):
            remaining = max(line.product_qty - line.qty_received, 0.0)
            if remaining:
                line.with_context(
                    _fleetone_purchase_short_close_token=_PURCHASE_SHORT_CLOSE_TOKEN
                ).write({"fleetone_short_closed_qty": remaining})

        self.with_context(
            _fleetone_purchase_short_close_token=_PURCHASE_SHORT_CLOSE_TOKEN
        ).write(
            {
                "fleetone_remaining_closed": True,
                "fleetone_remaining_close_reason": reason.strip(),
                "fleetone_remaining_closed_at": fields.Datetime.now(),
                "fleetone_remaining_closed_by_id": self.env.user.id,
            }
        )
        self.message_post(
            body=_("Remaining PO quantity closed without changing the immutable ordered quantity. Reason: %s")
            % reason.strip()
        )
        return True

    # -------------------------------------------------------------------------
    # Navigation
    # -------------------------------------------------------------------------
    def action_view_fleetone_receipts(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("PO Receipts"),
            "res_model": "stock.picking",
            "view_mode": "list,form",
            "domain": [("id", "in", self.picking_ids.ids)],
        }

    def action_view_fleetone_inventory_transactions(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("PO Inventory Transactions"),
            "res_model": "fleetone.inventory.transaction",
            "view_mode": "list,form",
            "domain": [("picking_id", "in", self.picking_ids.ids)],
        }

    def action_view_fleetone_vendor_history(self):
        self.ensure_one()
        History = self.env["fleetone.vendor.history"]
        rows = History.search(
            [
                ("vendor_id", "=", self.fleetone_vendor_id.id),
                ("source_model", "in", ("purchase.order", "stock.picking")),
            ]
        )
        relevant = rows.filtered(
            lambda row: (
                row.source_model == "purchase.order" and row.source_res_id == self.id
            )
            or (
                row.source_model == "stock.picking" and row.source_res_id in self.picking_ids.ids
            )
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("Vendor Purchase History"),
            "res_model": "fleetone.vendor.history",
            "view_mode": "list,form",
            "domain": [("id", "in", relevant.ids)],
        }

    def action_open_fleetone_vendor(self):
        self.ensure_one()
        if not self.fleetone_vendor_id:
            return False
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Vendor"),
            "res_model": "fleetone.vendor",
            "res_id": self.fleetone_vendor_id.id,
            "view_mode": "form",
        }

    def action_view_fleetone_vendor_returns(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Vendor Returns"),
            "res_model": "fleetone.inventory.return",
            "view_mode": "list,form",
            "domain": [
                ("vendor_id", "=", self.fleetone_vendor_id.id),
                ("location_id", "=", self.fleetone_receipt_location_id.id),
            ],
            "context": {
                "default_vendor_id": self.fleetone_vendor_id.id,
                "default_location_id": self.fleetone_receipt_location_id.id,
            },
        }

    def action_view_fleetone_source_inventory(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Receipt Location Inventory"),
            "res_model": "fleetone.inventory.master",
            "view_mode": "list,form",
            "domain": [("location_id", "=", self.fleetone_receipt_location_id.id)],
            "context": {"default_location_id": self.fleetone_receipt_location_id.id},
        }

    def action_duplicate_as_fleetone_draft(self):
        self.ensure_one()
        self._require_fleetone_purchase_user()
        duplicate = self.copy(
            {
                "fleetone_purchase_managed": True,
                "fleetone_purchase_source": "manual",
                "fleetone_issued_at": False,
                "fleetone_issued_by_id": False,
                "fleetone_remaining_closed": False,
                "fleetone_remaining_close_reason": False,
                "fleetone_remaining_closed_at": False,
                "fleetone_remaining_closed_by_id": False,
            }
        )
        return {
            "type": "ir.actions.act_window",
            "name": _("FleetOne Purchase Order"),
            "res_model": "purchase.order",
            "res_id": duplicate.id,
            "view_mode": "form",
        }

    def action_print_fleetone_purchase(self):
        self.ensure_one()
        return self.env.ref("fleetone_purchase.action_report_fleetone_purchase_order").report_action(self)

