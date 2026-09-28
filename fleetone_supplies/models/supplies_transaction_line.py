
# -*- coding: utf-8 -*-
"""FleetOne Supplies Issue detail lines and source-stock evidence."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

from .common import _SUPPLIES_LINE_INTERNAL_TOKEN


class FleetOneSuppliesTransactionLine(models.Model):
    _name = "fleetone.supplies.tx.line"
    _description = "FleetOne Supplies Issue Line"
    _inherit = "fleetone.supplies.access.mixin"
    _order = "id"

    transaction_id = fields.Many2one(
        "fleetone.supplies.tx",
        string="Supplies Issue",
        required=True,
        ondelete="cascade",
        index=True,
    )
    company_id = fields.Many2one(
        "res.company",
        related="transaction_id.company_id",
        store=True,
        readonly=True,
        index=True,
    )
    source_location_id = fields.Many2one(
        "stock.location",
        related="transaction_id.source_location_id",
        store=True,
        readonly=True,
        index=True,
    )
    recipient_id = fields.Many2one(
        "fleetone.driver",
        related="transaction_id.recipient_id",
        store=True,
        readonly=True,
        index=True,
    )
    employee_id = fields.Many2one(
        "hr.employee",
        related="transaction_id.employee_id",
        store=True,
        readonly=True,
        index=True,
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        related="transaction_id.vehicle_id",
        store=True,
        readonly=True,
        index=True,
    )
    department_id = fields.Many2one(
        "fleetone.department",
        related="transaction_id.department_id",
        store=True,
        readonly=True,
        index=True,
    )
    cost_code_id = fields.Many2one(
        "fleetone.cost.code",
        related="transaction_id.cost_code_id",
        store=True,
        readonly=True,
        index=True,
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
        readonly=True,
        index=True,
    )
    uom_id = fields.Many2one(
        "uom.uom",
        related="product_id.uom_id",
        store=True,
        readonly=True,
    )
    quantity = fields.Float(
        string="Issue Quantity",
        required=True,
        default=1.0,
        digits="Product Unit",
    )
    note = fields.Char(string="Line Note")
    analytic_tag_ids = fields.Many2many(
        "fleetone.cost.tag",
        "fleetone_supplies_line_cost_tag_rel",
        "line_id",
        "tag_id",
        string="Cost / Analytic Tags",
        help="Optional FleetOne Cost tags for filtering and operational analysis of this issue line.",
    )

    source_inventory_master_id = fields.Many2one(
        "fleetone.inventory.master",
        string="Source Inventory Profile",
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
        string="On Hand Now",
        compute="_compute_live_inventory",
        digits="Product Unit",
    )
    source_available_now = fields.Float(
        string="Available Now",
        compute="_compute_live_inventory",
        digits="Product Unit",
    )
    source_average_cost_now = fields.Float(
        string="Average Cost Now",
        compute="_compute_live_inventory",
        digits="Product Price",
    )
    source_quantity_before = fields.Float(digits="Product Unit", readonly=True, copy=False)
    source_available_before = fields.Float(digits="Product Unit", readonly=True, copy=False)
    source_quantity_after = fields.Float(digits="Product Unit", readonly=True, copy=False)
    source_average_cost = fields.Float(digits="Product Price", readonly=True, copy=False)
    actual_quantity = fields.Float(digits="Product Unit", readonly=True, copy=False)
    currency_id = fields.Many2one(
        "res.currency",
        related="company_id.currency_id",
        readonly=True,
    )
    issue_value = fields.Monetary(
        string="Issue Value",
        compute="_compute_issue_value",
        currency_field="currency_id",
    )
    posted_issue_value = fields.Monetary(
        string="Posted Issue Value",
        compute="_compute_posted_issue_value",
        store=True,
        currency_field="currency_id",
        help="Stable analytical value from completed quantity × captured source average cost.",
    )

    _positive_quantity = models.Constraint(
        "CHECK(quantity > 0)",
        "Supplies Issue Quantity must be greater than zero.",
    )
    _part_once_per_issue = models.Constraint(
        "UNIQUE(transaction_id, part_id)",
        "A Part can only appear once in the same Supplies Issue.",
    )

    @api.depends(
        "quantity",
        "source_average_cost",
        "source_average_cost_now",
        "transaction_id.state",
    )
    def _compute_issue_value(self):
        for line in self:
            unit_cost = (
                line.source_average_cost
                if line.transaction_id.state == "posted"
                else line.source_average_cost_now
            )
            line.issue_value = line.quantity * unit_cost

    @api.depends("actual_quantity", "source_average_cost")
    def _compute_posted_issue_value(self):
        for line in self:
            line.posted_issue_value = line.actual_quantity * line.source_average_cost

    @api.depends("part_id", "source_location_id")
    def _compute_live_inventory(self):
        Master = self.env["fleetone.inventory.master"]
        for line in self:
            line.source_on_hand_now = 0.0
            line.source_available_now = 0.0
            line.source_average_cost_now = 0.0
            if not line.part_id or not line.source_location_id:
                continue
            fallback_cost = line.product_id.with_company(line.company_id).standard_price
            line.source_average_cost_now = fallback_cost
            profile = line.source_inventory_master_id or Master.search([
                ("company_id", "=", line.company_id.id),
                ("part_id", "=", line.part_id.id),
                ("location_id", "=", line.source_location_id.id),
            ], limit=1)
            if profile:
                line.source_on_hand_now = profile.quantity_on_hand
                line.source_available_now = profile.available_quantity
                line.source_average_cost_now = profile.average_cost

    @api.model_create_multi
    def create(self, vals_list):
        protected = self._protected_evidence_fields()
        trusted = self.env.context.get("_fleetone_supplies_line_internal_token") is _SUPPLIES_LINE_INTERNAL_TOKEN
        if not trusted and any(protected.intersection(vals) for vals in vals_list):
            raise AccessError(_("Supplies posting evidence is workflow-controlled."))
        parent_ids = [vals.get("transaction_id") for vals in vals_list if vals.get("transaction_id")]
        parents = self.env["fleetone.supplies.tx"].browse(parent_ids)
        if any(parent.state != "draft" for parent in parents):
            raise AccessError(_("Supplies Issue Lines can only be created while the document is Draft."))

        # A friendly duplicate check complements the database constraint. The
        # models.Constraint remains the race-safe final backstop.
        seen_pairs = set()
        for vals in vals_list:
            transaction_id = vals.get("transaction_id")
            part_id = vals.get("part_id")
            pair = (transaction_id, part_id)
            if transaction_id and part_id:
                if pair in seen_pairs or self.search_count([
                    ("transaction_id", "=", transaction_id),
                    ("part_id", "=", part_id),
                ]):
                    raise ValidationError(_("A Part can only appear once in the same Supplies Issue."))
                seen_pairs.add(pair)

        records = super().create(vals_list)
        records._validate_business_line(check_available=False)
        return records

    def write(self, vals):
        protected = self._protected_evidence_fields()
        trusted = self.env.context.get("_fleetone_supplies_line_internal_token") is _SUPPLIES_LINE_INTERNAL_TOKEN
        if protected.intersection(vals) and not trusted:
            raise AccessError(_("Supplies posting evidence is workflow-controlled."))
        if not trusted and any(line.transaction_id.state != "draft" for line in self):
            raise AccessError(_("Supplies Issue Lines are editable only while the document is Draft."))
        readiness_input_changed = bool({"part_id", "quantity"}.intersection(vals))
        result = super().write(vals)
        if not trusted:
            self._validate_business_line(check_available=False)
            if readiness_input_changed:
                # A prior Check Availability may have captured source evidence
                # while the document remained Draft. Part/quantity edits make
                # that readiness snapshot stale even though no Stock Move exists.
                self._clear_readiness_evidence()
        return result

    def unlink(self):
        if any(line.transaction_id.state != "draft" for line in self):
            raise AccessError(_("Supplies Issue Lines can only be deleted while the document is Draft."))
        return super().unlink()

    @api.model
    def _protected_evidence_fields(self):
        return {
            "source_inventory_master_id",
            "stock_move_id",
            "source_quantity_before",
            "source_available_before",
            "source_quantity_after",
            "source_average_cost",
            "actual_quantity",
        }

    def _internal_write(self, vals):
        return self.with_context(
            _fleetone_supplies_line_internal_token=_SUPPLIES_LINE_INTERNAL_TOKEN
        ).write(vals)

    def _clear_readiness_evidence(self):
        """Forget source/move snapshots when Draft inputs are changed or reset."""
        if not self:
            return True
        return self._internal_write({
            "source_inventory_master_id": False,
            "stock_move_id": False,
            "source_quantity_before": 0.0,
            "source_available_before": 0.0,
            "source_quantity_after": 0.0,
            "source_average_cost": 0.0,
            "actual_quantity": 0.0,
        })

    def _validate_business_line(self, check_available=False):
        for line in self:
            if not line.transaction_id:
                continue
            if line.quantity <= 0:
                raise ValidationError(_("Issue Quantity must be greater than zero."))
            if not line.part_id:
                raise ValidationError(_("Part is required."))
            if line.part_id.company_id != line.company_id:
                raise ValidationError(_("Every issued Part must belong to the Supplies Issue company."))
            if line.part_id.state != "active":
                raise ValidationError(_("Only Active FleetOne Parts may be issued as supplies."))
            if any(not tag.active for tag in line.analytic_tag_ids):
                raise ValidationError(_("Only active Cost / Analytic Tags may be used on a Supplies Issue."))
            if check_available:
                profile = line.source_inventory_master_id
                on_hand = profile.quantity_on_hand if profile else line.source_on_hand_now
                available = profile.available_quantity if profile else line.source_available_now
                if on_hand + 0.000001 < line.quantity:
                    raise ValidationError(_(
                        "Not enough on-hand stock for %(part)s. Required %(required)s, on hand %(on_hand)s.",
                        part=line.part_id.display_name,
                        required=line.quantity,
                        on_hand=on_hand,
                    ))
                if available + 0.000001 < line.quantity:
                    raise ValidationError(_(
                        "Not enough unreserved stock for %(part)s. Required %(required)s, available %(available)s.",
                        part=line.part_id.display_name,
                        required=line.quantity,
                        available=available,
                    ))
        return True

    def _validate_reserved_or_available(self):
        self.ensure_one()
        move = self.stock_move_id
        if not move:
            raise ValidationError(_("Odoo Stock Move is missing."))
        if move.state != "assigned":
            raise ValidationError(_(
                "Odoo could not fully reserve %(part)s from %(location)s. Resolve the stock/reservation conflict and retry.",
                part=self.part_id.display_name,
                location=self.source_location_id.display_name,
            ))
        return True

    def action_open_part(self):
        self._require_supplies_viewer()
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
        self._require_supplies_viewer()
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

    def action_open_stock_move(self):
        self._require_supplies_viewer()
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

