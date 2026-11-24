# -*- coding: utf-8 -*-
"""FleetOne Fluid Ticket workflow.

This addon owns non-fuel fluid usage such as oil, coolant and hydraulic fluid.
Conventional fuel tanks, pumps, fuel-interface import and MPG/GPH remain owned
by ``fleetone_fuel`` (#15).
"""

from datetime import timedelta
import math

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from odoo.addons.fleetone_inventory.models.common import _LEDGER_CREATE_TOKEN
from odoo.addons.fleetone_inventory.models.inventory_master import (
    _INVENTORY_MASTER_OWNER_TOKEN,
)

from .common import _FLUID_LIFECYCLE_TOKEN, _FLUID_STOCK_LINK_TOKEN


class FleetOneFluidTicket(models.Model):
    _name = "fleetone.fluid.ticket"
    _description = "FleetOne Fluid Ticket"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "transaction_date desc, id desc"

    name = fields.Char(
        string="Fluid Ticket",
        required=True,
        default="New",
        copy=False,
        readonly=True,
        index=True,
        tracking=True,
    )
    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
        index=True,
        tracking=True,
    )
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("validated", "Validated"),
            ("waiting_stock", "Waiting Stock"),
            ("posted", "Posted"),
            ("waiting_void_stock", "Waiting Void Stock"),
            ("voided", "Voided"),
            ("cancelled", "Cancelled"),
        ],
        required=True,
        default="draft",
        copy=False,
        index=True,
        tracking=True,
    )
    tagged = fields.Boolean(
        string="Tagged for Batch Post",
        default=False,
        index=True,
        tracking=True,
        help="FleetWise-compatible marker used by the Post Tagged Tickets process.",
    )
    transaction_date = fields.Datetime(
        required=True,
        default=fields.Datetime.now,
        index=True,
        tracking=True,
    )
    responsible_user_id = fields.Many2one(
        "res.users",
        string="Responsible",
        default=lambda self: self.env.user,
        tracking=True,
        domain="[('share', '=', False)]",
    )
    external_reference = fields.Char(index=True, tracking=True)

    # ------------------------------------------------------------------
    # Unit / component / fluid identity
    # ------------------------------------------------------------------
    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Unit",
        required=True,
        ondelete="restrict",
        index=True,
        tracking=True,
        check_company=True,
    )
    component_id = fields.Many2one(
        "fleetone.component.registry",
        string="Serviced Component",
        ondelete="restrict",
        index=True,
        tracking=True,
        check_company=True,
        domain="[('company_id', '=', company_id), ('vehicle_id', '=', vehicle_id), ('state', '=', 'installed')]",
        help="Optional installed component receiving/consuming this fluid.",
    )
    fluid_type_id = fields.Many2one(
        "fleetone.fluid.type",
        string="Fluid Type",
        required=True,
        ondelete="restrict",
        index=True,
        tracking=True,
        domain="['&', ('active', '=', True), '|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    fluid_category = fields.Selection(
        related="fluid_type_id.category",
        store=True,
        readonly=True,
        index=True,
    )
    inventory_mode = fields.Selection(
        [
            ("stock", "Issue from Inventory"),
            ("external", "External / Non-Stock Consumption"),
        ],
        required=True,
        default="stock",
        tracking=True,
        index=True,
    )
    part_id = fields.Many2one(
        "fleetone.part",
        string="Fluid Inventory Part",
        ondelete="restrict",
        index=True,
        tracking=True,
        check_company=True,
        domain="[('company_id', '=', company_id), ('state', '=', 'active')]",
    )
    uom_id = fields.Many2one(
        "uom.uom",
        string="UoM",
        required=True,
        ondelete="restrict",
        tracking=True,
    )
    quantity = fields.Float(
        required=True,
        digits="Product Unit",
        default=1.0,
        tracking=True,
    )
    cost_code_id = fields.Many2one(
        "fleetone.cost.code",
        string="Cost Code",
        ondelete="restrict",
        tracking=True,
        domain="['&', ('applies_to_fluid', '=', True), '|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )

    # ------------------------------------------------------------------
    # Inventory / cost evidence
    # ------------------------------------------------------------------
    source_location_id = fields.Many2one(
        "stock.location",
        string="Issue From",
        ondelete="restrict",
        index=True,
        tracking=True,
        check_company=True,
        domain="[('usage', '=', 'internal'), ('fleetone_inventory_enabled', '=', True), ('company_id', 'in', (False, company_id))]",
    )
    consumption_location_id = fields.Many2one(
        "stock.location",
        string="Consumption Location",
        ondelete="restrict",
        readonly=True,
        copy=False,
        check_company=True,
        help="Snapshot of the non-internal destination used by the Odoo Stock issue.",
    )
    inventory_master_id = fields.Many2one(
        "fleetone.inventory.master",
        string="Inventory Profile",
        readonly=True,
        copy=False,
        ondelete="restrict",
    )
    quantity_before = fields.Float(
        digits="Product Unit", readonly=True, copy=False
    )
    quantity_after = fields.Float(
        digits="Product Unit", readonly=True, copy=False
    )
    unit_cost = fields.Float(
        digits="Product Price",
        readonly=True,
        copy=False,
        help="Frozen cost per unit used for this posted fluid transaction.",
    )
    external_unit_cost = fields.Float(
        string="External Unit Cost",
        digits="Product Price",
        tracking=True,
        help="Used only for External / Non-Stock fluid consumption.",
    )
    currency_id = fields.Many2one(
        "res.currency", related="company_id.currency_id", store=True, readonly=True
    )
    total_cost = fields.Monetary(
        compute="_compute_total_cost",
        store=True,
        currency_field="currency_id",
        readonly=True,
    )
    picking_id = fields.Many2one(
        "stock.picking",
        string="Odoo Fluid Issue",
        readonly=True,
        copy=False,
        ondelete="restrict",
    )
    stock_move_id = fields.Many2one(
        "stock.move",
        string="Odoo Fluid Stock Move",
        readonly=True,
        copy=False,
        ondelete="restrict",
    )
    void_picking_id = fields.Many2one(
        "stock.picking",
        string="Odoo Void Reversal",
        readonly=True,
        copy=False,
        ondelete="restrict",
    )
    void_stock_move_id = fields.Many2one(
        "stock.move",
        string="Void Reversal Move",
        readonly=True,
        copy=False,
        ondelete="restrict",
    )

    # ------------------------------------------------------------------
    # Meter evidence and sequential analytics
    # ------------------------------------------------------------------
    meter_id = fields.Many2one(
        "fleetone.vehicle.meter",
        string="Unit Meter",
        ondelete="restrict",
        index=True,
        tracking=True,
        domain="[('vehicle_id', '=', vehicle_id), ('is_primary', '=', True), ('active', '=', True), ('state', '=', 'active')]",
    )
    meter_reading_value = fields.Float(
        string="Meter Reading",
        digits=(16, 4),
        tracking=True,
    )
    meter_reading_id = fields.Many2one(
        "fleetone.vehicle.meter.line",
        string="Authoritative Meter Reading",
        readonly=True,
        copy=False,
        ondelete="restrict",
    )
    meter_lifetime_value = fields.Float(
        string="Lifetime Meter Snapshot", compute="_compute_lifetime_meter_value", store=True,
        digits=(16, 4), readonly=True,
        help="Physical snapshot plus continuity offset, so consumption analysis continues after meter replacement.",
    )

    @api.depends("meter_reading_value", "meter_id", "meter_id.reading_offset")
    def _compute_lifetime_meter_value(self):
        for record in self:
            record.meter_lifetime_value = record.meter_reading_value + (record.meter_id.reading_offset if record.meter_id else 0.0)

    meter_type_snapshot = fields.Selection(
        [
            ("odometer", "Odometer"),
            ("hour", "Hour Meter (Legacy)"),
            ("hours", "Hour Meter"),
            ("cycles", "Cycle Meter"),
            ("other", "Other Meter"),
        ],
        readonly=True,
        copy=False,
    )
    previous_ticket_id = fields.Many2one(
        "fleetone.fluid.ticket",
        string="Previous Comparable Ticket",
        readonly=True,
        copy=False,
        ondelete="set null",
    )
    meter_delta = fields.Float(
        string="Meter Delta",
        digits=(16, 4),
        readonly=True,
        copy=False,
    )
    consumption_per_100 = fields.Float(
        string="Consumption / 100 Meter Units",
        digits=(16, 6),
        readonly=True,
        copy=False,
    )
    cost_per_meter_unit = fields.Monetary(
        string="Cost / Meter Unit",
        currency_field="currency_id",
        readonly=True,
        copy=False,
    )

    # ------------------------------------------------------------------
    # Validation / audit
    # ------------------------------------------------------------------
    validation_state = fields.Selection(
        [
            ("pending", "Pending"),
            ("valid", "Valid"),
            ("warning", "Warning"),
            ("error", "Error"),
        ],
        required=True,
        default="pending",
        readonly=True,
        copy=False,
        index=True,
        tracking=True,
    )
    validation_note = fields.Text(readonly=True, copy=False)
    validated_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    validated_at = fields.Datetime(readonly=True, copy=False)
    posted_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    posted_at = fields.Datetime(readonly=True, copy=False)
    voided_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    voided_at = fields.Datetime(readonly=True, copy=False)
    void_reason = fields.Text(readonly=True, copy=False)
    service_note = fields.Text()

    inventory_transaction_count = fields.Integer(compute="_compute_related_counts")
    document_count = fields.Integer(compute="_compute_related_counts")

    _ticket_company_unique = models.Constraint(
        "UNIQUE(name, company_id)",
        "Fluid Ticket number must be unique per company.",
    )
    _quantity_positive = models.Constraint(
        "CHECK(quantity > 0)",
        "Fluid Ticket quantity must be greater than zero.",
    )
    _external_cost_nonnegative = models.Constraint(
        "CHECK(external_unit_cost >= 0)",
        "External Unit Cost cannot be negative.",
    )
    _meter_reading_nonnegative = models.Constraint(
        "CHECK(meter_reading_value >= 0)",
        "Meter Reading cannot be negative.",
    )

    # ------------------------------------------------------------------
    # Access helpers
    # ------------------------------------------------------------------
    def _require_fluid_user(self):
        if not (
            self.env.is_superuser()
            or self.env.user.has_group("fleetone_fluid.group_fleetone_fluid_user")
        ):
            raise AccessError(_("FleetOne Fluid User access is required."))
        return True

    def _require_fluid_manager(self):
        if not (
            self.env.is_superuser()
            or self.env.user.has_group("fleetone_fluid.group_fleetone_fluid_manager")
        ):
            raise AccessError(_("FleetOne Fluid Manager access is required."))
        return True

    def _is_internal_lifecycle(self):
        return (
            self.env.context.get("_fleetone_fluid_lifecycle_token")
            is _FLUID_LIFECYCLE_TOKEN
        )

    def _internal_write(self, values):
        return self.with_context(
            _fleetone_fluid_lifecycle_token=_FLUID_LIFECYCLE_TOKEN
        ).write(values)

    # ------------------------------------------------------------------
    # ORM normalization and protection
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.is_superuser():
            self._require_fluid_user()
        clean_values = []
        for source in vals_list:
            vals = self._prepare_ticket_defaults(dict(source))
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code(
                    "fleetone.fluid.ticket"
                ) or "New"
            vals.pop("state", None)
            for field_name in (
                "validation_state",
                "validation_note",
                "validated_by_id",
                "validated_at",
                "posted_by_id",
                "posted_at",
                "voided_by_id",
                "voided_at",
                "void_reason",
                "picking_id",
                "stock_move_id",
                "void_picking_id",
                "void_stock_move_id",
                "meter_reading_id",
                "inventory_master_id",
                "quantity_before",
                "quantity_after",
                "unit_cost",
                "meter_type_snapshot", "meter_lifetime_value",
                "previous_ticket_id",
                "meter_delta",
                "consumption_per_100",
                "cost_per_meter_unit",
                "consumption_location_id",
            ):
                vals.pop(field_name, None)
            clean_values.append(vals)
        records = super().create(clean_values)
        records._check_business_consistency()
        return records

    def write(self, vals):
        vals = dict(vals)
        internal = self._is_internal_lifecycle()
        if not internal:
            self._require_fluid_user()
            if "state" in vals and any(vals["state"] != record.state for record in self):
                raise AccessError(_("Use the Fluid Ticket workflow actions to change Status."))

            system_fields = {
                "validation_state",
                "validation_note",
                "validated_by_id",
                "validated_at",
                "posted_by_id",
                "posted_at",
                "voided_by_id",
                "voided_at",
                "void_reason",
                "picking_id",
                "stock_move_id",
                "void_picking_id",
                "void_stock_move_id",
                "meter_reading_id",
                "inventory_master_id",
                "quantity_before",
                "quantity_after",
                "unit_cost",
                "meter_type_snapshot", "meter_lifetime_value",
                "previous_ticket_id",
                "meter_delta",
                "consumption_per_100",
                "cost_per_meter_unit",
                "consumption_location_id",
            }
            if system_fields.intersection(vals):
                raise AccessError(_("Fluid posting, cost, stock and meter evidence is system-controlled."))

            business_fields = {
                "company_id",
                "transaction_date",
                "external_reference",
                "vehicle_id",
                "component_id",
                "fluid_type_id",
                "inventory_mode",
                "part_id",
                "uom_id",
                "quantity",
                "cost_code_id",
                "source_location_id",
                "external_unit_cost",
                "meter_id",
                "meter_reading_value",
            }
            if business_fields.intersection(vals) and any(record.state != "draft" for record in self):
                raise AccessError(_("Fluid Ticket business values are locked after validation."))

            if "tagged" in vals and any(
                record.state in {"posted", "voided", "cancelled"} for record in self
            ):
                raise AccessError(_("Posted, Voided or Cancelled tickets cannot be tagged."))

            if "service_note" in vals and any(record.state in {"posted", "voided"} for record in self):
                self._require_fluid_manager()

        result = super().write(vals)
        self._check_business_consistency()
        return result

    def unlink(self):
        self._require_fluid_manager()
        if any(record.state not in {"draft", "cancelled"} for record in self):
            raise AccessError(_("Only Draft or Cancelled Fluid Tickets can be deleted."))
        return super().unlink()

    def copy(self, default=None):
        self.ensure_one()
        default = dict(default or {})
        default.update({
            "name": "New",
            "state": "draft",
            "tagged": False,
            "validation_state": "pending",
            "external_reference": False,
        })
        return super().copy(default)

    # ------------------------------------------------------------------
    # Onchange / validation
    # ------------------------------------------------------------------
    @api.model
    def _prepare_ticket_defaults(self, vals):
        vehicle = self.env["fleet.vehicle"].browse(vals.get("vehicle_id")).exists()
        company = vehicle.company_id if vehicle else self.env.company
        vals.setdefault("company_id", company.id)
        company = self.env["res.company"].browse(vals["company_id"])
        fluid_type = self.env["fleetone.fluid.type"].browse(vals.get("fluid_type_id")).exists()
        explicit_uom = "uom_id" in vals
        if fluid_type:
            vals.setdefault("inventory_mode", fluid_type.integration_mode)
            vals.setdefault("part_id", fluid_type.default_part_id.id or False)
            vals.setdefault("uom_id", fluid_type.uom_id.id)
            vals.setdefault("cost_code_id", (fluid_type.cost_code_id or company.fleetone_fluid_default_cost_code_id).id or False)
        part = self.env["fleetone.part"].browse(vals.get("part_id")).exists()
        if part and not explicit_uom:
            vals["uom_id"] = part.uom_id.id
        if vals.get("inventory_mode", "stock") == "stock" and "source_location_id" not in vals:
            operational = vehicle.fleetone_location_id if vehicle else False
            if operational:
                vals["source_location_id"] = operational._get_inventory_source_location(required=True).id
            else:
                vals["source_location_id"] = company.fleetone_fluid_default_source_location_id.id or False
        if vehicle and "meter_id" not in vals:
            vals["meter_id"] = vehicle.fleetone_primary_meter_id.id or False
        if "meter_reading_value" not in vals and vals.get("meter_id"):
            vals["meter_reading_value"] = self.env["fleetone.vehicle.meter"].browse(vals["meter_id"]).current_value
        return vals

    def _lock_ticket_operation(self):
        self.check_access("write")
        self.flush_recordset()
        for record_id in sorted(self.ids):
            self.env.cr.execute("SELECT pg_advisory_xact_lock(hashtext(%s), %s)",
                                ("fleetone.fluid.ticket", record_id))
        self.invalidate_recordset()
        return True

    @api.onchange("vehicle_id")
    def _onchange_vehicle_id(self):
        for record in self:
            record.component_id = False
            if record.vehicle_id:
                record.company_id = record.vehicle_id.company_id or record.company_id
                record.meter_id = record.vehicle_id.fleetone_primary_meter_id
                if record.meter_id:
                    record.meter_reading_value = record.meter_id.current_value

    @api.onchange("fluid_type_id")
    def _onchange_fluid_type_id(self):
        for record in self:
            fluid_type = record.fluid_type_id
            if not fluid_type:
                continue
            record.inventory_mode = fluid_type.integration_mode
            record.part_id = fluid_type.default_part_id
            record.uom_id = fluid_type.uom_id
            record.cost_code_id = fluid_type.cost_code_id or record.company_id.fleetone_fluid_default_cost_code_id
            if record.inventory_mode == "stock" and not record.source_location_id:
                operational = record.vehicle_id.fleetone_location_id
                record.source_location_id = (operational.fleetone_inventory_source_location_id if operational
                                             else record.company_id.fleetone_fluid_default_source_location_id)

    @api.onchange("part_id")
    def _onchange_part_id(self):
        for record in self:
            if record.part_id:
                record.uom_id = record.part_id.uom_id

    @api.constrains(
        "company_id",
        "vehicle_id",
        "component_id",
        "fluid_type_id",
        "inventory_mode",
        "part_id",
        "uom_id",
        "source_location_id",
        "cost_code_id",
    )
    def _check_business_consistency(self):
        for record in self:
            company = record.company_id
            if record.vehicle_id and record.vehicle_id.company_id != company:
                raise ValidationError(_("Unit must belong to the Fluid Ticket company."))
            if record.component_id:
                if record.component_id.company_id != company:
                    raise ValidationError(_("Serviced Component must belong to the Fluid Ticket company."))
                if record.state in {"draft", "validated", "waiting_stock"} and (record.component_id.vehicle_id != record.vehicle_id or record.component_id.state != "installed"):
                    raise ValidationError(_("Serviced Component must be installed on the selected Unit."))
            if record.fluid_type_id.company_id and record.fluid_type_id.company_id != company:
                raise ValidationError(_("Fluid Type is not available for this company."))
            if record.cost_code_id and record.cost_code_id.company_id and record.cost_code_id.company_id != company:
                raise ValidationError(_("Cost Code must belong to the Fluid Ticket company/shared scope."))

            if record.inventory_mode == "stock":
                if not record.part_id:
                    raise ValidationError(_("Inventory Part is required when fluid is issued from stock."))
                if record.part_id.company_id != company or record.part_id.state != "active":
                    raise ValidationError(_("Inventory Part must be an Active Part in the Fluid Ticket company."))
                if record.uom_id and record.part_id.uom_id != record.uom_id:
                    raise ValidationError(_("Stock-issued Fluid Tickets must use the Inventory Part's stock UoM."))
                if not record.source_location_id:
                    raise ValidationError(_("Issue From location is required for stock-issued fluid."))
                if (
                    not record.source_location_id.active
                    or record.source_location_id.usage != "internal"
                    or not record.source_location_id.fleetone_inventory_enabled
                ):
                    raise ValidationError(_("Issue From must be an active FleetOne internal Inventory Location."))
                if record.source_location_id.company_id and record.source_location_id.company_id != company:
                    raise ValidationError(_("Issue From location must belong to the Fluid Ticket company."))
            elif record.inventory_mode == "external" and record.external_unit_cost < 0:
                raise ValidationError(_("External Unit Cost cannot be negative."))

    def _meter_is_required(self):
        self.ensure_one()
        return bool(self.fluid_type_id.meter_required or self.company_id.fleetone_fluid_require_meter)

    def _previous_comparable_ticket(self):
        self.ensure_one()
        domain = [
            ("company_id", "=", self.company_id.id),
            ("vehicle_id", "=", self.vehicle_id.id),
            ("fluid_type_id", "=", self.fluid_type_id.id),
            ("component_id", "=", self.component_id.id or False),
            ("state", "=", "posted"),
            ("transaction_date", "<=", self.transaction_date),
        ]
        if self.meter_id:
            domain.extend([("meter_id.meter_type", "=", self.meter_id.meter_type),
                           ("meter_id.uom", "=", self.meter_id.uom)])
        else:
            domain.append(("meter_id", "=", False))
        candidates = self.search(domain, order="transaction_date desc, id desc")
        # For equal timestamps only a lower database id is chronologically prior.
        return candidates.filtered(
            lambda ticket: ticket.id != self.id
            and (
                ticket.transaction_date < self.transaction_date
                or (ticket.transaction_date == self.transaction_date and ticket.id < self.id)
            )
        )[:1]

    def _evaluate_validation(self):
        """Return `(state, note)` without changing controlled evidence."""
        self.ensure_one()
        self._check_business_consistency()
        messages = []
        warning = False

        if not math.isfinite(self.quantity) or self.quantity <= 0:
            return "error", _("Fluid quantity must be greater than zero.")
        if not math.isfinite(self.meter_reading_value) or self.meter_reading_value < 0:
            return "error", _("Meter snapshot must be finite and non-negative.")
        if not math.isfinite(self.external_unit_cost) or self.external_unit_cost < 0:
            return "error", _("External Unit Cost must be finite and non-negative.")
        if self._meter_is_required() and not self.meter_id:
            return "error", _("A Unit Meter is required for this Fluid Type/company policy.")
        if self.meter_id and self.meter_id.vehicle_id != self.vehicle_id:
            return "error", _("Selected Meter does not belong to the Unit.")
        if self.meter_id and (not self.meter_id.active or self.meter_id.state != "active"):
            return "error", _("Selected Meter must be active.")

        fluid_type = self.fluid_type_id
        if fluid_type.max_quantity_per_ticket and self.quantity > fluid_type.max_quantity_per_ticket:
            message = _(
                "Quantity %.4f exceeds the Fluid Type threshold %.4f."
            ) % (self.quantity, fluid_type.max_quantity_per_ticket)
            if self.company_id.fleetone_fluid_block_quantity_outlier:
                return "error", message
            warning = True
            messages.append(message)

        previous = self._previous_comparable_ticket()
        if previous and self.meter_id:
            delta = self.meter_lifetime_value - previous.meter_lifetime_value
            if delta < 0:
                return "error", _(
                    "Meter Reading cannot be lower than the previous comparable Fluid Ticket (%s)."
                ) % previous.meter_lifetime_value
            if fluid_type.minimum_meter_delta and delta < fluid_type.minimum_meter_delta:
                warning = True
                messages.append(_(
                    "Meter delta %.4f is below the Fluid Type minimum %.4f."
                ) % (delta, fluid_type.minimum_meter_delta))
            if delta > 0 and fluid_type.max_consumption_per_100:
                consumption = self.quantity * 100.0 / delta
                if consumption > fluid_type.max_consumption_per_100:
                    message = _(
                        "Consumption %.6f per 100 meter units exceeds the Fluid Type threshold %.6f."
                    ) % (consumption, fluid_type.max_consumption_per_100)
                    if self.company_id.fleetone_fluid_block_consumption_outlier:
                        return "error", message
                    warning = True
                    messages.append(message)

        if self.inventory_mode == "stock":
            profile = self.env["fleetone.inventory.master"].get_or_create_controlled_profile(
                self.part_id,
                self.source_location_id,
                token=_INVENTORY_MASTER_OWNER_TOKEN,
            )
            available = profile.available_quantity
            if self.company_id.fleetone_fluid_prevent_negative_stock and available < self.quantity:
                return "error", _(
                    "Insufficient stock. On Hand is %.4f and this ticket requires %.4f."
                ) % (available, self.quantity)
            if not available:
                warning = True
                messages.append(_("The selected Inventory Profile currently has zero On Hand."))

        if warning:
            return "warning", "\n".join(messages)
        return "valid", _("Fluid Ticket validation completed successfully.")

    # ------------------------------------------------------------------
    # Workflow
    # ------------------------------------------------------------------
    def action_validate(self):
        self._require_fluid_user()
        for record in self:
            if record.state == "validated":
                continue
            if record.state != "draft":
                raise UserError(_("Only Draft Fluid Tickets can be validated."))
            validation_state, note = record._evaluate_validation()
            if validation_state == "error":
                record._internal_write({
                    "validation_state": "error",
                    "validation_note": note,
                })
                raise ValidationError(note)
            record._internal_write({
                "state": "validated",
                "validation_state": validation_state,
                "validation_note": note,
                "validated_by_id": self.env.user.id,
                "validated_at": fields.Datetime.now(),
                "meter_type_snapshot": record.meter_id.meter_type if record.meter_id else False,
            })
        return True

    def action_reset_to_draft(self):
        self._require_fluid_user()
        for record in self:
            if record.state != "validated":
                raise UserError(_("Only a Validated ticket without stock posting can return to Draft."))
            if record.picking_id or record.meter_reading_id:
                raise UserError(_("This ticket already has controlled posting evidence and cannot return to Draft."))
            record._internal_write({
                "state": "draft",
                "validation_state": "pending",
                "validation_note": False,
                "validated_by_id": False,
                "validated_at": False,
            })
        return True

    def action_tag(self):
        self._require_fluid_user()
        for record in self:
            if record.state not in {"draft", "validated"}:
                raise UserError(_("Only Draft or Validated tickets can be tagged."))
            record.write({"tagged": True})
        return True

    def action_untag(self):
        self._require_fluid_user()
        for record in self:
            if record.state not in {"draft", "validated"}:
                raise UserError(_("Only Draft or Validated tickets can be untagged."))
            record.write({"tagged": False})
        return True

    def action_cancel(self):
        self._require_fluid_user()
        for record in self:
            if record.state not in {"draft", "validated", "waiting_stock"}:
                raise UserError(_("Only Draft, Validated or Waiting Stock tickets can be cancelled."))
            if record.picking_id and record.picking_id.state not in {"cancel", "draft"}:
                raise UserError(_("Cancel the linked Odoo Stock Picking first, then cancel this ticket."))
            record._internal_write({"state": "cancelled", "tagged": False})
        return True

    def _warehouse(self):
        self.ensure_one()
        warehouse = self.source_location_id.warehouse_id
        if not warehouse:
            warehouse = self.company_id.fleetone_inventory_default_warehouse_id
        if not warehouse:
            warehouse = self.env["stock.warehouse"].search(
                [("company_id", "=", self.company_id.id)], limit=1
            )
        if not warehouse:
            raise UserError(_("No Odoo Warehouse is available for the Fluid Ticket company."))
        return warehouse

    def _prepare_inventory_snapshot(self):
        self.ensure_one()
        if self.inventory_mode != "stock":
            return False
        profile = self.env["fleetone.inventory.master"].get_or_create_controlled_profile(
            self.part_id,
            self.source_location_id,
            token=_INVENTORY_MASTER_OWNER_TOKEN,
        )
        if self.company_id.fleetone_fluid_prevent_negative_stock and profile.available_quantity < self.quantity:
            raise ValidationError(_(
                "Insufficient stock at posting time. On Hand is %.4f and this ticket requires %.4f."
            ) % (profile.quantity_on_hand, self.quantity))
        destination = self.company_id.fleetone_fluid_consumption_location_id
        if not destination:
            destination = self._warehouse().out_type_id.default_location_dest_id
        if not destination:
            raise ValidationError(_("Configure a Fluid Consumption Location in FleetOne Settings."))
        if destination.usage == "internal":
            raise ValidationError(_("Fluid Consumption Location must be a non-internal Odoo Stock Location."))
        self._internal_write({
            "inventory_master_id": profile.id,
            "quantity_before": profile.quantity_on_hand,
            "unit_cost": profile.average_cost,
            "consumption_location_id": destination.id,
        })
        return profile

    def _create_issue_picking(self):
        self.ensure_one()
        warehouse = self._warehouse()
        picking_type = warehouse.out_type_id
        destination = self.consumption_location_id
        if not destination:
            raise ValidationError(_("Fluid Consumption Location is missing."))
        picking = self.env["stock.picking"].with_context(
            _fleetone_fluid_stock_link_token=_FLUID_STOCK_LINK_TOKEN
        ).create({
            "picking_type_id": picking_type.id,
            "location_id": self.source_location_id.id,
            "location_dest_id": destination.id,
            "origin": self.name,
            "fleetone_vehicle_id": self.vehicle_id.id,
            "fleetone_fluid_ticket_id": self.id,
            "fleetone_fluid_flow": "issue",
        })
        move = self.env["stock.move"].with_context(
            _fleetone_fluid_stock_link_token=_FLUID_STOCK_LINK_TOKEN
        ).create({
            "name": self.fluid_type_id.display_name,
            "product_id": self.part_id.product_id.id,
            "product_uom_qty": self.quantity,
            "product_uom": self.uom_id.id,
            "price_unit": self.unit_cost,
            "picking_id": picking.id,
            "location_id": self.source_location_id.id,
            "location_dest_id": destination.id,
            "fleetone_part_id": self.part_id.id,
            "fleetone_vehicle_id": self.vehicle_id.id,
            "fleetone_fluid_ticket_id": self.id,
            "fleetone_fluid_flow": "issue",
        })
        self._internal_write({"picking_id": picking.id, "stock_move_id": move.id})
        return picking

    def action_post(self):
        self._require_fluid_user()
        self._lock_ticket_operation()
        for record in self:
            if record.state == "posted":
                continue
            if record.state == "draft":
                record.action_validate()
            if record.state == "waiting_stock":
                if not record.picking_id or record.picking_id.state != "done":
                    raise UserError(_("The linked Odoo Stock Picking is not Done yet."))
                record._finalize_posting()
                continue
            if record.state != "validated":
                raise UserError(_("Only Draft/Validated Fluid Tickets can be posted."))

            if record.inventory_mode == "stock":
                record._prepare_inventory_snapshot()
                picking = record.picking_id or record._create_issue_picking()
                if picking.state == "done":
                    record._finalize_posting()
                    continue
                result = picking.button_validate()
                if isinstance(result, dict) or picking.state != "done":
                    record._internal_write({"state": "waiting_stock"})
                    return result if isinstance(result, dict) else record.action_open_picking()
                record._finalize_posting()
            else:
                record._internal_write({
                    "unit_cost": record.external_unit_cost,
                    "quantity_before": 0.0,
                    "quantity_after": 0.0,
                })
                record._finalize_posting()
        return True

    def action_sync_stock_result(self):
        self._require_fluid_user()
        self._lock_ticket_operation()
        for record in self:
            if record.state == "waiting_stock":
                if not record.picking_id or record.picking_id.state != "done":
                    raise UserError(_("The linked Odoo Fluid Issue is not Done yet."))
                record._finalize_posting()
            elif record.state == "waiting_void_stock":
                if not record.void_picking_id or record.void_picking_id.state != "done":
                    raise UserError(_("The linked Odoo Void Reversal is not Done yet."))
                record._finalize_void_stock()
            else:
                raise UserError(_("This ticket is not waiting for an Odoo Stock result."))
        return True

    def _ensure_meter_evidence(self):
        self.ensure_one()
        if self.meter_reading_id or not self.meter_id:
            return self.meter_reading_id
        reading = self.env["fleetone.vehicle.meter"].create_reading_from_source(
            self.vehicle_id,
            self.meter_reading_value,
            reading_date=self.transaction_date,
            source="fluid",
            reference=self.name,
            post=self.company_id.fleetone_fluid_post_meter_reading,
            meter=self.meter_id, source_model=self._name, source_res_id=self.id,
        )
        self._internal_write({"meter_reading_id": reading.id})
        return reading

    def _append_inventory_ledger(self, move, quantity, quantity_before, quantity_after, note=False,
                                 cost_before=None, cost_after=None):
        self.ensure_one()
        if not move:
            return False
        existing = self.env["fleetone.inventory.transaction"].search([
            ("source_model", "=", self._name),
            ("source_res_id", "=", self.id),
            ("stock_move_id", "=", move.id),
        ], limit=1)
        if existing:
            return existing
        return self.env["fleetone.inventory.transaction"].create_from_owner({
            "company_id": self.company_id.id,
            "transaction_date": fields.Datetime.now() if quantity > 0 else self.transaction_date,
            "transaction_type": "fluid",
            "part_id": self.part_id.id,
            "location_from_id": move.location_id.id,
            "location_to_id": move.location_dest_id.id,
            "quantity": quantity,
            "quantity_before": quantity_before,
            "quantity_after": quantity_after,
            "unit_cost": self.unit_cost,
            "cost_before": self.unit_cost if cost_before is None else cost_before,
            "cost_after": self.unit_cost if cost_after is None else cost_after,
            "vehicle_id": self.vehicle_id.id,
            "picking_id": move.picking_id.id,
            "stock_move_id": move.id,
            "source_model": self._name,
            "source_res_id": self.id,
            "source_reference": self.name,
            "note": note or _("Fluid Consumption"),
        }, _LEDGER_CREATE_TOKEN)

    def _finalize_posting(self):
        self.ensure_one()
        if self.state == "posted":
            return True
        if self.inventory_mode == "stock":
            if not self.picking_id or self.picking_id.state != "done":
                raise UserError(_("Odoo Stock must be Done before Fluid posting can finish."))
            move = self.stock_move_id or self.picking_id.move_ids.filtered(
                lambda item: item.product_id == self.part_id.product_id and item.state != "cancel"
            )[:1]
            if not move or move.state != "done":
                raise UserError(_("Completed Odoo Stock Move evidence is missing."))
            actual_qty = move.quantity
            if self.uom_id.compare(actual_qty, self.quantity) != 0:
                raise UserError(_(
                    "Fluid Ticket is an all-at-once stock issue. Odoo completed %.4f but the ticket requires %.4f."
                ) % (actual_qty, self.quantity))
            profile = self.inventory_master_id
            profile._lock_cost_profile()
            quantity_after = profile.quantity_on_hand
            profile.apply_controlled_average_cost(
                profile.average_cost,
                quantity_after,
                token=_INVENTORY_MASTER_OWNER_TOKEN,
            )
            self._internal_write({"quantity_after": quantity_after, "stock_move_id": move.id})
            self._append_inventory_ledger(
                move,
                -actual_qty,
                self.quantity_before,
                quantity_after,
            )

        self._ensure_meter_evidence()
        self._internal_write({
            "state": "posted",
            "tagged": False,
            "posted_by_id": self.env.user.id,
            "posted_at": fields.Datetime.now(),
        })
        self._recompute_analysis_from_history()
        self._recover_neighbors_after_change()
        self.message_post(body=_("Fluid Ticket posted with controlled stock/cost/meter evidence."))
        return True

    # ------------------------------------------------------------------
    # Controlled void with physical stock reversal
    # ------------------------------------------------------------------
    def action_open_void_wizard(self):
        self.ensure_one()
        self._require_fluid_manager()
        if self.state != "posted":
            raise UserError(_("Only a Posted Fluid Ticket can be voided."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Void Fluid Ticket"),
            "res_model": "fleetone.fluid.void.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_ticket_id": self.id},
        }

    def _void_with_reason(self, reason):
        self.ensure_one()
        self._require_fluid_manager()
        self._lock_ticket_operation()
        if self.state == "voided":
            return True
        reason = (reason or "").strip()
        if not reason:
            raise ValidationError(_("Void Reason is required."))
        if self.state != "posted":
            raise UserError(_("Only a Posted Fluid Ticket can be voided."))
        self._internal_write({"void_reason": reason})
        if self.inventory_mode != "stock":
            self._finalize_void_without_stock()
            return True

        if not self.void_picking_id:
            self._create_void_picking()
        if self.void_picking_id.state != "done":
            result = self.void_picking_id.button_validate()
            if isinstance(result, dict) or self.void_picking_id.state != "done":
                self._internal_write({"state": "waiting_void_stock"})
                return result if isinstance(result, dict) else self.action_open_void_picking()
        self._finalize_void_stock()
        return True

    def _create_void_picking(self):
        self.ensure_one()
        if not self.picking_id or self.picking_id.state != "done":
            raise UserError(_("The original Odoo Fluid Issue must be Done before it can be reversed."))
        warehouse = self._warehouse()
        picking_type = warehouse.in_type_id
        picking = self.env["stock.picking"].with_context(
            _fleetone_fluid_stock_link_token=_FLUID_STOCK_LINK_TOKEN
        ).create({
            "picking_type_id": picking_type.id,
            "location_id": self.consumption_location_id.id,
            "location_dest_id": self.source_location_id.id,
            "origin": _("Void %s") % self.name,
            "fleetone_vehicle_id": self.vehicle_id.id,
            "fleetone_fluid_ticket_id": self.id,
            "fleetone_fluid_flow": "void_reversal",
        })
        move = self.env["stock.move"].with_context(
            _fleetone_fluid_stock_link_token=_FLUID_STOCK_LINK_TOKEN
        ).create({
            "name": _("Void %s") % self.fluid_type_id.display_name,
            "product_id": self.part_id.product_id.id,
            "product_uom_qty": self.quantity,
            "product_uom": self.uom_id.id,
            "price_unit": self.unit_cost,
            "picking_id": picking.id,
            "location_id": self.consumption_location_id.id,
            "location_dest_id": self.source_location_id.id,
            "fleetone_part_id": self.part_id.id,
            "fleetone_vehicle_id": self.vehicle_id.id,
            "fleetone_fluid_ticket_id": self.id,
            "fleetone_fluid_flow": "void_reversal",
        })
        self._internal_write({"void_picking_id": picking.id, "void_stock_move_id": move.id})
        return picking

    def _finalize_void_without_stock(self):
        self.ensure_one()
        self._internal_write({
            "state": "voided",
            "tagged": False,
            "voided_by_id": self.env.user.id,
            "voided_at": fields.Datetime.now(),
        })
        self.message_post(body=_("Fluid Ticket voided: %s") % self.void_reason)
        self._recover_neighbors_after_change()
        return True

    def _finalize_void_stock(self):
        self.ensure_one()
        if not self.void_picking_id or self.void_picking_id.state != "done":
            raise UserError(_("The Odoo Void Reversal must be Done first."))
        move = self.void_stock_move_id or self.void_picking_id.move_ids.filtered(
            lambda item: item.product_id == self.part_id.product_id and item.state != "cancel"
        )[:1]
        if not move or move.state != "done":
            raise UserError(_("Completed Void Reversal Stock Move evidence is missing."))
        actual_qty = move.quantity
        if self.uom_id.compare(actual_qty, self.quantity) != 0:
            raise UserError(_("Void reversal must return the full Fluid Ticket quantity."))
        profile = self.inventory_master_id
        profile._lock_cost_profile()
        quantity_before = profile.quantity_on_hand - actual_qty
        quantity_after = profile.quantity_on_hand
        old_cost = profile.average_cost
        new_cost = profile._weighted_cost_after_receipt(
            max(quantity_before, 0.0), old_cost, actual_qty, self.unit_cost)
        profile.apply_controlled_average_cost(
            new_cost, quantity_after, token=_INVENTORY_MASTER_OWNER_TOKEN)
        self._append_inventory_ledger(
            move,
            actual_qty,
            quantity_before,
            quantity_after,
            note=_("Fluid Ticket Void Reversal: %s") % self.void_reason,
            cost_before=old_cost, cost_after=new_cost,
        )
        self._internal_write({
            "state": "voided",
            "tagged": False,
            "voided_by_id": self.env.user.id,
            "voided_at": fields.Datetime.now(),
            "void_stock_move_id": move.id,
        })
        self.message_post(body=_("Fluid Ticket voided after physical stock reversal: %s") % self.void_reason)
        self._recover_neighbors_after_change()
        return True

    # ------------------------------------------------------------------
    # Sequential analysis / recovery
    # ------------------------------------------------------------------
    def _recompute_analysis_from_history(self):
        for record in self:
            if record.state != "posted":
                continue
            previous = record._previous_comparable_ticket()
            meter_delta = 0.0
            consumption_per_100 = 0.0
            cost_per_meter_unit = 0.0
            if previous and record.meter_id:
                meter_delta = record.meter_lifetime_value - previous.meter_lifetime_value
                if meter_delta > 0:
                    consumption_per_100 = record.quantity * 100.0 / meter_delta
                    cost_per_meter_unit = record.total_cost / meter_delta
            record._internal_write({
                "previous_ticket_id": previous.id if previous else False,
                "meter_delta": meter_delta,
                "consumption_per_100": consumption_per_100,
                "cost_per_meter_unit": cost_per_meter_unit,
            })
        return True

    def _recover_neighbors_after_change(self):
        self.ensure_one()
        later = self.search([
            ("company_id", "=", self.company_id.id),
            ("vehicle_id", "=", self.vehicle_id.id),
            ("fluid_type_id", "=", self.fluid_type_id.id),
            ("state", "=", "posted"),
            ("transaction_date", ">=", self.transaction_date),
        ], order="transaction_date, id")
        later._recompute_analysis_from_history()
        return True

    @api.model
    def recover_ticket_sequence(self, company, vehicle=False, date_from=False, date_to=False):
        self._require_fluid_manager()
        if not self.env.su and company not in self.env.companies:
            raise AccessError(_("Recovery company is outside your allowed companies."))
        domain = [("company_id", "=", company.id), ("state", "=", "posted")]
        if vehicle:
            domain.append(("vehicle_id", "=", vehicle.id))
        if date_from:
            domain.append(("transaction_date", ">=", date_from))
        if date_to:
            domain.append(("transaction_date", "<=", date_to))
        tickets = self.search(domain, order="vehicle_id, fluid_type_id, transaction_date, id")
        tickets._recompute_analysis_from_history()
        return tickets

    # ------------------------------------------------------------------
    # Computes and navigation
    # ------------------------------------------------------------------
    @api.depends("quantity", "unit_cost", "external_unit_cost", "inventory_mode")
    def _compute_total_cost(self):
        for record in self:
            cost = record.unit_cost if record.unit_cost or record.inventory_mode == "stock" else record.external_unit_cost
            record.total_cost = record.quantity * cost

    def _compute_related_counts(self):
        Transaction = self.env["fleetone.inventory.transaction"]
        Document = self.env["fleetone.document"]
        for record in self:
            record.inventory_transaction_count = Transaction.search_count([
                ("source_model", "=", record._name),
                ("source_res_id", "=", record.id),
            ])
            try:
                Document.check_access("read")
            except AccessError:
                record.document_count = 0
            else:
                record.document_count = Document.search_count([
                    ("fluid_ticket_id", "=", record.id),
                ])

    def action_use_current_meter(self):
        self._require_fluid_user()
        for record in self:
            if record.state != "draft":
                raise UserError(_("Current Meter can only be copied into a Draft ticket."))
            meter = record.vehicle_id.fleetone_primary_meter_id
            if not meter:
                raise UserError(_("The Unit has no active primary FleetOne Meter."))
            record.write({"meter_id": meter.id, "meter_reading_value": meter.current_value})
        return True

    def action_open_record(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "res_model": self._name, "res_id": self.id, "view_mode": "form"}

    def action_open_vehicle(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "res_model": "fleet.vehicle", "res_id": self.vehicle_id.id, "view_mode": "form"}

    def action_open_component(self):
        self.ensure_one()
        if not self.component_id:
            return False
        return {"type": "ir.actions.act_window", "res_model": "fleetone.component.registry", "res_id": self.component_id.id, "view_mode": "form"}

    def action_open_inventory_profile(self):
        self.ensure_one()
        if not self.inventory_master_id:
            return False
        return {"type": "ir.actions.act_window", "res_model": "fleetone.inventory.master", "res_id": self.inventory_master_id.id, "view_mode": "form"}

    def action_open_meter_reading(self):
        self.ensure_one()
        if not self.meter_reading_id:
            return False
        return {"type": "ir.actions.act_window", "res_model": "fleetone.vehicle.meter.line", "res_id": self.meter_reading_id.id, "view_mode": "form"}

    def action_open_picking(self):
        self.ensure_one()
        if not self.picking_id:
            return False
        return {"type": "ir.actions.act_window", "res_model": "stock.picking", "res_id": self.picking_id.id, "view_mode": "form"}

    def action_open_void_picking(self):
        self.ensure_one()
        if not self.void_picking_id:
            return False
        return {"type": "ir.actions.act_window", "res_model": "stock.picking", "res_id": self.void_picking_id.id, "view_mode": "form"}

    def action_open_previous_comparable(self):
        self.ensure_one()
        previous = self._previous_comparable_ticket()
        if not previous:
            raise UserError(_("No earlier comparable Posted Fluid Ticket was found."))
        return {
            "type": "ir.actions.act_window",
            "res_model": self._name,
            "res_id": previous.id,
            "view_mode": "form",
        }

    def action_open_previous_ticket(self):
        self.ensure_one()
        if not self.previous_ticket_id:
            return False
        return {"type": "ir.actions.act_window", "res_model": self._name, "res_id": self.previous_ticket_id.id, "view_mode": "form"}

    def action_view_inventory_transactions(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Fluid Inventory Transactions"),
            "res_model": "fleetone.inventory.transaction",
            "view_mode": "list,form",
            "domain": [("source_model", "=", self._name), ("source_res_id", "=", self.id)],
        }

    def action_view_documents(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Fluid Documents"),
            "res_model": "fleetone.document",
            "view_mode": "list,form",
            "domain": [("fluid_ticket_id", "=", self.id)],
            "context": {
                "default_document_scope": "fluid",
                "default_fluid_ticket_id": self.id,
                "default_vehicle_id": self.vehicle_id.id,
                "default_component_id": self.component_id.id if self.component_id else False,
                "default_company_id": self.company_id.id,
            },
        }

    def action_new_document(self):
        self.ensure_one()
        action = self.action_view_documents()
        action.update({"view_mode": "form", "views": [(False, "form")], "target": "current", "domain": []})
        return action

    def action_print_ticket(self):
        self.ensure_one()
        return self.env.ref("fleetone_fluid.action_report_fleetone_fluid_ticket").report_action(self)

    @api.model
    def _cron_schedule_exception_reviews(self):
        activity_type = self.env.ref(
            "fleetone_fluid.mail_activity_type_fluid_review",
            raise_if_not_found=False,
        )
        if not activity_type:
            return True
        now = fields.Datetime.now()
        tickets = self.search([
            ("company_id", "in", self.env.companies.ids),
            ("state", "in", ["validated", "waiting_stock", "waiting_void_stock"]),
            ("write_date", "<=", now),
        ])
        for ticket in tickets:
            stale_days = max(ticket.company_id.fleetone_fluid_stale_review_days or 1, 1)
            if ticket.write_date and ticket.write_date > now - timedelta(days=stale_days):
                continue
            if ticket.activity_ids.filtered(lambda activity: activity.activity_type_id == activity_type):
                continue
            user = ticket.responsible_user_id or ticket.create_uid
            ticket.activity_schedule(
                activity_type.id,
                user_id=user.id,
                summary=_("Review pending Fluid Ticket %s") % ticket.name,
                note=ticket.validation_note or _("Fluid Ticket requires operational review."),
            )
        return True


