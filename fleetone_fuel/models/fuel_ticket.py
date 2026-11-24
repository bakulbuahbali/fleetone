


# -*- coding: utf-8 -*-
"""FleetOne Fuel Ticket lifecycle, meter evidence, MPG/GPH and tank issue posting."""

from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from odoo.addons.fleetone_inventory.models.common import _LEDGER_CREATE_TOKEN
from odoo.addons.fleetone_inventory.models.inventory_master import _INVENTORY_MASTER_OWNER_TOKEN

from .common import _FUEL_LIFECYCLE_TOKEN, _FUEL_STOCK_LINK_TOKEN


class FleetOneFuelTicket(models.Model):
    _name = "fleetone.fuel.ticket"
    _description = "FleetOne Fuel Ticket"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "transaction_date desc, id desc"

    name = fields.Char(string="Fuel Ticket", required=True, default="New", copy=False, readonly=True, index=True, tracking=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True, tracking=True)
    state = fields.Selection([
        ("draft", "Draft"), ("validated", "Validated"), ("waiting_stock", "Waiting Stock"),
        ("posted", "Posted"), ("waiting_void_stock", "Waiting Void Stock"),
        ("voided", "Voided"), ("cancelled", "Cancelled")
    ], required=True, default="draft", copy=False, index=True, tracking=True)
    tagged = fields.Boolean(string="Tagged for Batch Post", default=False, copy=False, index=True, tracking=True)
    transaction_date = fields.Datetime(required=True, default=fields.Datetime.now, index=True, tracking=True)
    source_kind = fields.Selection([
        ("manual", "Manual Entry"), ("pump_import", "Pump Interface Import"), ("external_vendor", "External Vendor")
    ], required=True, default="manual", index=True, tracking=True)
    external_reference = fields.Char(index=True, tracking=True)
    import_batch_id = fields.Many2one("fleetone.fuel.import.batch", readonly=True, copy=False, ondelete="set null", index=True)
    responsible_user_id = fields.Many2one("res.users", default=lambda self: self.env.user, tracking=True, domain="[('share', '=', False)]", string='Fuel Ticket Owner')

    vehicle_id = fields.Many2one(
        "fleet.vehicle", string="Unit", required=True, ondelete="restrict", index=True, tracking=True, check_company=True,
        domain="[('company_id', '=', company_id), ('fleetone_unit_id', '!=', False)]"
    )
    driver_id = fields.Many2one("hr.employee", string="Driver", ondelete="restrict", index=True, tracking=True)
    fuel_type_id = fields.Many2one(
        "fleetone.fuel.type", string="Fuel Type", required=True, ondelete="restrict", index=True, tracking=True,
        domain="['&', ('active', '=', True), '|', ('company_id', '=', False), ('company_id', '=', company_id)]"
    )
    tank_id = fields.Many2one(
        "fleetone.fuel.tank", string="Fuel Tank", ondelete="restrict", index=True, tracking=True,
        domain="[('company_id', '=', company_id), ('fuel_type_id', '=', fuel_type_id), ('state', '=', 'active')]"
    )
    pump_id = fields.Many2one(
        "fleetone.fuel.pump", string="Fuel Pump", ondelete="restrict", index=True, tracking=True,
        domain="[('tank_id', '=', tank_id), ('state', '=', 'active')]"
    )
    vendor_id = fields.Many2one(
        "fleetone.vendor", string="Fuel Vendor", ondelete="restrict", index=True, tracking=True, check_company=True,
        domain="[('company_id', '=', company_id), ('active', '=', True)]"
    )
    part_id = fields.Many2one("fleetone.part", string="Fuel Part", ondelete="restrict", index=True, readonly=True, copy=False)
    uom_id = fields.Many2one("uom.uom", string="UoM", required=True, ondelete="restrict", tracking=True)
    quantity = fields.Float(required=True, digits="Product Unit", tracking=True)
    cost_code_id = fields.Many2one("fleetone.cost.code", string="Cost Code", ondelete="restrict", tracking=True, domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]")

    source_location_id = fields.Many2one("stock.location", string="Tank Stock Location", readonly=True, copy=False, ondelete="restrict")
    consumption_location_id = fields.Many2one("stock.location", string="Fuel Consumption Location", readonly=True, copy=False, ondelete="restrict")
    inventory_master_id = fields.Many2one("fleetone.inventory.master", string="Inventory Profile", readonly=True, copy=False, ondelete="restrict")
    quantity_before = fields.Float(digits="Product Unit", readonly=True, copy=False)
    quantity_after = fields.Float(digits="Product Unit", readonly=True, copy=False)
    average_cost_before = fields.Float(digits="Product Price", readonly=True, copy=False)
    unit_cost = fields.Float(digits="Product Price", readonly=True, copy=False)
    external_unit_cost = fields.Float(digits="Product Price", tracking=True, help="Required for External Vendor tickets without a managed Tank issue.")
    currency_id = fields.Many2one("res.currency", related="company_id.currency_id", store=True, readonly=True)
    total_cost = fields.Monetary(compute="_compute_total_cost", store=True, currency_field="currency_id", readonly=True)
    picking_id = fields.Many2one("stock.picking", string="Fuel Issue", readonly=True, copy=False, ondelete="restrict")
    stock_move_id = fields.Many2one("stock.move", string="Fuel Issue Move", readonly=True, copy=False, ondelete="restrict")
    void_picking_id = fields.Many2one("stock.picking", string="Void Fuel Return", readonly=True, copy=False, ondelete="restrict")
    void_stock_move_id = fields.Many2one("stock.move", string="Void Return Move", readonly=True, copy=False, ondelete="restrict")

    meter_id = fields.Many2one(
        "fleetone.vehicle.meter", string="Primary Unit Meter", ondelete="restrict", index=True, tracking=True,
        domain="[('vehicle_id', '=', vehicle_id), ('is_primary', '=', True), ('active', '=', True), ('state', '=', 'active')]"
    )
    meter_reading_value = fields.Float(string="Meter Reading", digits=(16, 4), tracking=True)
    meter_reading_id = fields.Many2one("fleetone.vehicle.meter.line", string="Authoritative Meter Reading", readonly=True, copy=False, ondelete="restrict")
    meter_type_snapshot = fields.Selection([("odometer", "Odometer"), ("hour", "Hour Meter"), ("other", "Other Meter")], readonly=True, copy=False, index=True)
    previous_ticket_id = fields.Many2one("fleetone.fuel.ticket", string="Previous Comparable Ticket", readonly=True, copy=False, ondelete="set null")
    meter_delta = fields.Float(digits=(16, 4), readonly=True, copy=False)
    efficiency_mode = fields.Selection([
        ("mpg", "Distance / Volume"), ("gph", "Volume / Hour"), ("none", "Not Calculated")
    ], required=True, default="none", readonly=True, copy=False, index=True)
    mpg = fields.Float(string="Distance / Volume (MPG-style)", digits=(16, 6), readonly=True, copy=False)
    gph = fields.Float(string="Volume / Hour (GPH-style)", digits=(16, 6), readonly=True, copy=False)
    cost_per_meter_unit = fields.Monetary(currency_field="currency_id", readonly=True, copy=False)

    validation_state = fields.Selection([
        ("pending", "Pending"), ("valid", "Valid"), ("warning", "Warning"), ("error", "Error")
    ], required=True, default="pending", readonly=True, copy=False, index=True, tracking=True)
    anomaly = fields.Boolean(compute="_compute_anomaly", store=True, index=True)
    validation_note = fields.Text(readonly=True, copy=False)
    validated_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    validated_at = fields.Datetime(readonly=True, copy=False)
    posted_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    posted_at = fields.Datetime(readonly=True, copy=False)
    voided_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    voided_at = fields.Datetime(readonly=True, copy=False)
    void_reason = fields.Text(readonly=True, copy=False)
    notes = fields.Text(tracking=True)

    _quantity_positive = models.Constraint("CHECK(quantity > 0)", "Fuel Ticket quantity must be greater than zero.")
    _external_cost_nonnegative = models.Constraint("CHECK(external_unit_cost >= 0)", "External Fuel Unit Cost cannot be negative.")
    _meter_nonnegative = models.Constraint("CHECK(meter_reading_value >= 0)", "Fuel Ticket meter reading cannot be negative.")

    @api.depends("quantity", "unit_cost")
    def _compute_total_cost(self):
        for rec in self:
            rec.total_cost = rec.quantity * rec.unit_cost

    @api.depends("validation_state")
    def _compute_anomaly(self):
        for rec in self:
            rec.anomaly = rec.validation_state in {"warning", "error"}

    @api.model_create_multi
    def create(self, vals_list):
        trusted = self.env.context.get("_fleetone_fuel_lifecycle_token") is _FUEL_LIFECYCLE_TOKEN
        cleaned = []
        for source in vals_list:
            vals = dict(source)
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.fuel.ticket") or "New"
            if not trusted and set(vals).intersection(self._protected_fields()):
                raise AccessError(_("Fuel workflow evidence cannot be supplied directly."))
            cleaned.append(vals)
        return super().create(cleaned)

    def write(self, vals):
        trusted = self.env.context.get("_fleetone_fuel_lifecycle_token") is _FUEL_LIFECYCLE_TOKEN
        if not trusted and set(vals).intersection(self._protected_fields()):
            raise AccessError(_("Fuel workflow state/evidence can only be changed by controlled Fuel actions."))
        if not trusted:
            business_inputs = {
                "company_id", "transaction_date", "source_kind", "vehicle_id", "driver_id", "fuel_type_id",
                "tank_id", "pump_id", "vendor_id", "uom_id", "quantity", "cost_code_id",
                "external_unit_cost", "meter_id", "meter_reading_value",
            }
            if self.filtered(lambda r: r.state != "draft") and business_inputs.intersection(vals):
                raise AccessError(_("Reset a Validated ticket to Draft before changing Fuel business inputs."))
            immutable = self.filtered(lambda r: r.state in {"posted", "voided"})
            allowed = {"notes", "responsible_user_id"}
            if immutable and set(vals) - allowed:
                raise AccessError(_("Posted/Voided Fuel Tickets are historical evidence. Use controlled Void/Recovery actions."))
        return super().write(vals)

    def unlink(self):
        if self.filtered(lambda r: r.state not in {"draft", "cancelled"}):
            raise AccessError(_("Only Draft or Cancelled Fuel Tickets may be deleted."))
        if not self.env.user.has_group("fleetone_fuel.group_fleetone_fuel_manager"):
            raise AccessError(_("FleetOne Fuel Manager access is required to delete Fuel Tickets."))
        return super().unlink()

    @api.model
    def _protected_fields(self):
        return {
            "state", "part_id", "source_location_id", "consumption_location_id", "inventory_master_id",
            "quantity_before", "quantity_after", "average_cost_before", "unit_cost", "picking_id", "stock_move_id",
            "void_picking_id", "void_stock_move_id", "meter_reading_id", "meter_type_snapshot", "previous_ticket_id",
            "meter_delta", "efficiency_mode", "mpg", "gph", "cost_per_meter_unit", "validation_state", "validation_note",
            "validated_by_id", "validated_at", "posted_by_id", "posted_at", "voided_by_id", "voided_at", "void_reason",
            "import_batch_id",
        }

    def _internal_write(self, vals):
        return self.with_context(_fleetone_fuel_lifecycle_token=_FUEL_LIFECYCLE_TOKEN).write(vals)

    def _require_user(self):
        if not self.env.user.has_group("fleetone_fuel.group_fleetone_fuel_user"):
            raise AccessError(_("FleetOne Fuel User access is required."))

    def _require_manager(self):
        if not self.env.user.has_group("fleetone_fuel.group_fleetone_fuel_manager"):
            raise AccessError(_("FleetOne Fuel Manager access is required."))

    @api.onchange("fuel_type_id")
    def _onchange_fuel_type(self):
        for rec in self:
            if rec.fuel_type_id:
                rec.uom_id = rec.fuel_type_id.uom_id
                rec.cost_code_id = rec.fuel_type_id.cost_code_id
                if rec.fuel_type_id.part_id:
                    rec.part_id = rec.fuel_type_id.part_id

    @api.onchange("tank_id")
    def _onchange_tank(self):
        for rec in self:
            if rec.tank_id:
                rec.fuel_type_id = rec.tank_id.fuel_type_id
                rec.uom_id = rec.tank_id.uom_id
                rec.pump_id = False

    @api.onchange("pump_id")
    def _onchange_pump(self):
        for rec in self:
            if rec.pump_id:
                rec.tank_id = rec.pump_id.tank_id

    @api.onchange("vehicle_id")
    def _onchange_vehicle(self):
        for rec in self:
            if rec.vehicle_id:
                meter = self.env["fleetone.vehicle.meter"].search([
                    ("vehicle_id", "=", rec.vehicle_id.id), ("is_primary", "=", True), ("state", "=", "active"), ("active", "=", True)
                ], limit=1)
                rec.meter_id = meter

    @api.constrains("company_id", "vehicle_id", "fuel_type_id", "tank_id", "pump_id", "vendor_id", "driver_id", "uom_id")
    def _check_scope_and_identity(self):
        for rec in self:
            if not rec.vehicle_id.fleetone_unit_id:
                raise ValidationError(_("Fuel Tickets require a FleetOne-managed Unit."))
            if rec.vehicle_id.company_id != rec.company_id:
                raise ValidationError(_("Unit and Fuel Ticket must belong to the same company."))
            if rec.fuel_type_id.company_id and rec.fuel_type_id.company_id != rec.company_id:
                raise ValidationError(_("Fuel Type must belong to the Fuel Ticket company or be shared."))
            if rec.tank_id and (rec.tank_id.company_id != rec.company_id or rec.tank_id.fuel_type_id != rec.fuel_type_id):
                raise ValidationError(_("Fuel Tank must match the Ticket company and Fuel Type."))
            if rec.pump_id and rec.pump_id.tank_id != rec.tank_id:
                raise ValidationError(_("Fuel Pump must belong to the selected Fuel Tank."))
            if rec.vendor_id:
                if rec.vendor_id.company_id != rec.company_id:
                    raise ValidationError(_("Fuel Vendor must belong to the Fuel Ticket company."))
                if not rec.vendor_id.partner_id.fleetone_is_fuel_vendor:
                    raise ValidationError(_("The selected Vendor Contact must be marked as Fuel / Fluid Vendor."))
            if rec.driver_id and rec.driver_id.company_id and rec.driver_id.company_id != rec.company_id:
                raise ValidationError(_("Driver must belong to the Fuel Ticket company."))
            if rec.fuel_type_id.uom_id and not rec.fuel_type_id.uom_id._has_common_reference(rec.uom_id):
                raise ValidationError(_("Fuel Ticket UoM must be compatible with the Fuel Type UoM."))

    @api.constrains("state", "tank_id", "source_kind")
    def _check_source_contract(self):
        for rec in self:
            if rec.source_kind != "external_vendor" and not rec.tank_id:
                raise ValidationError(_("Manual/Pump-import Fuel Tickets require a managed Fuel Tank."))

    @api.constrains("source_kind", "external_reference", "company_id", "pump_id")
    def _check_pump_import_identity(self):
        for rec in self:
            if rec.source_kind != "pump_import":
                continue
            if not (rec.external_reference or "").strip():
                raise ValidationError(_("Pump-import Fuel Tickets require an External Reference."))
            if self.search_count([
                ("id", "!=", rec.id), ("company_id", "=", rec.company_id.id),
                ("source_kind", "=", "pump_import"), ("external_reference", "=", rec.external_reference),
                ("pump_id", "=", rec.pump_id.id),
            ]):
                raise ValidationError(_("The same Pump / External Reference fuel transaction already exists."))

    def action_use_current_meter(self):
        self._require_user()
        for rec in self:
            meter = rec.meter_id or self.env["fleetone.vehicle.meter"].search([
                ("vehicle_id", "=", rec.vehicle_id.id), ("is_primary", "=", True), ("state", "=", "active"), ("active", "=", True)
            ], limit=1)
            if not meter:
                raise UserError(_("The Unit has no active primary Meter."))
            rec.meter_id = meter
            rec.meter_reading_value = meter.current_value
        return True

    def action_open_previous_ticket(self):
        self.ensure_one()
        previous = self._find_previous_ticket()
        if not previous:
            raise UserError(_("No previous comparable posted Fuel Ticket was found."))
        return {"type": "ir.actions.act_window", "res_model": "fleetone.fuel.ticket", "res_id": previous.id, "view_mode": "form"}

    def _find_previous_ticket(self):
        self.ensure_one()
        return self.search([
            ("id", "!=", self.id), ("vehicle_id", "=", self.vehicle_id.id), ("fuel_type_id", "=", self.fuel_type_id.id),
            ("state", "=", "posted"), ("transaction_date", "<", self.transaction_date)
        ], order="transaction_date desc, id desc", limit=1)

    def _effective_efficiency_mode(self):
        self.ensure_one()
        configured = self.fuel_type_id.efficiency_mode
        meter_type = self.meter_id.meter_type if self.meter_id else self.meter_type_snapshot
        if configured == "mpg":
            return "mpg"
        if configured == "gph":
            return "gph"
        if configured == "none":
            return "none"
        return "gph" if meter_type == "hour" else ("mpg" if meter_type == "odometer" else "none")

    def _compute_efficiency_payload(self):
        self.ensure_one()
        previous = self._find_previous_ticket()
        delta = 0.0
        mpg = gph = cost_per_meter = 0.0
        mode = self._effective_efficiency_mode()
        if previous and self.meter_reading_value and previous.meter_reading_value:
            delta = self.meter_reading_value - previous.meter_reading_value
            if delta > 0 and self.quantity > 0:
                if mode == "mpg":
                    mpg = delta / self.quantity
                elif mode == "gph":
                    gph = self.quantity / delta
                cost_per_meter = self.total_cost / delta if self.total_cost else 0.0
        return {"previous_ticket_id": previous.id if previous else False, "meter_delta": delta, "efficiency_mode": mode, "mpg": mpg, "gph": gph, "cost_per_meter_unit": cost_per_meter}

    def _effective_range(self, mode):
        self.ensure_one()
        Param = self.env["ir.config_parameter"].sudo()
        model = self.vehicle_id.model_id
        if mode == "mpg":
            enabled = Param.get_param("fleetone_base.validate_mpg_range", "True") in {"True", "1", True}
            low = (
                self.vehicle_id.fleetone_expected_mpg_min
                or model.fleetone_expected_mpg_min
                or self.fuel_type_id.mpg_min
                or float(Param.get_param("fleetone_base.mpg_min", 0.0) or 0.0)
            )
            high = (
                self.vehicle_id.fleetone_expected_mpg_max
                or model.fleetone_expected_mpg_max
                or self.fuel_type_id.mpg_max
                or float(Param.get_param("fleetone_base.mpg_max", 0.0) or 0.0)
            )
        elif mode == "gph":
            enabled = Param.get_param("fleetone_base.validate_gph_range", "False") in {"True", "1", True}
            low = (
                self.vehicle_id.fleetone_expected_gph_min
                or model.fleetone_expected_gph_min
                or self.fuel_type_id.gph_min
                or float(Param.get_param("fleetone_base.gph_min", 0.0) or 0.0)
            )
            high = (
                self.vehicle_id.fleetone_expected_gph_max
                or model.fleetone_expected_gph_max
                or self.fuel_type_id.gph_max
                or float(Param.get_param("fleetone_base.gph_max", 0.0) or 0.0)
            )
        else:
            return False, 0.0, 0.0
        return enabled, low, high

    def _evaluate_validation(self):
        self.ensure_one()
        errors, warnings = [], []
        if self.quantity <= 0:
            errors.append(_("Quantity must be greater than zero."))
        if self.fuel_type_id.max_quantity_per_ticket and self.quantity > self.fuel_type_id.max_quantity_per_ticket:
            warnings.append(_("Fuel quantity exceeds the Fuel Type ticket threshold."))
        if self.source_kind != "external_vendor":
            if not self.tank_id or self.tank_id.state != "active":
                errors.append(_("A currently Active Fuel Tank is required."))
            if self.pump_id and self.pump_id.state != "active":
                errors.append(_("The selected Fuel Pump is not Active."))
            if self.tank_id and not self.company_id.fleetone_link_fuel_with_inventory:
                errors.append(_("Managed Fuel Tanks require Link Fuel Tanks with Inventory to be enabled."))
        if self.source_kind == "external_vendor" and self.external_unit_cost < 0:
            errors.append(_("External Unit Cost cannot be negative."))
        require_meter = self.fuel_type_id.require_meter or self.company_id.fleetone_fuel_require_meter
        if require_meter and (not self.meter_id or self.meter_reading_value <= 0):
            errors.append(_("An active primary Meter and positive meter reading are required."))
        if self.meter_id and self.meter_id.vehicle_id != self.vehicle_id:
            errors.append(_("The selected Meter does not belong to the Unit."))
        previous = self._find_previous_ticket()
        if previous and self.meter_reading_value and self.meter_reading_value < previous.meter_reading_value:
            errors.append(_("Meter reading is lower than the previous comparable posted Fuel Ticket."))
        if previous and self.meter_reading_value:
            delta = self.meter_reading_value - previous.meter_reading_value
            max_jump = float(self.env["ir.config_parameter"].sudo().get_param("fleetone_base.max_meter_jump", 0.0) or 0.0)
            if max_jump and delta > max_jump:
                warnings.append(_("Meter delta %.4f exceeds the configured maximum jump %.4f.") % (delta, max_jump))
        if self.company_id.fleetone_fuel_check_vehicle_capacity and self.vehicle_id.fleetone_tank_capacity and self.quantity > self.vehicle_id.fleetone_tank_capacity:
            warnings.append(_("Fuel quantity exceeds the Unit tank-capacity master value."))
        if errors:
            return "error", "\n".join(errors + warnings)
        payload = self._compute_efficiency_payload()
        value = payload["mpg"] if payload["efficiency_mode"] == "mpg" else payload["gph"]
        enabled, low, high = self._effective_range(payload["efficiency_mode"])
        if enabled and value:
            if (low and value < low) or (high and value > high):
                warnings.append(_("Fuel efficiency is outside the configured %(mode)s range (%(low).4f - %(high).4f).", mode=payload["efficiency_mode"].upper(), low=low, high=high))
        if previous and payload["meter_delta"] <= 0 and self.meter_reading_value:
            warnings.append(_("No positive meter delta exists against the previous comparable ticket."))
        return ("warning", "\n".join(warnings)) if warnings else ("valid", _("Fuel Ticket validation completed successfully."))

    def action_validate(self):
        self._require_user()
        for rec in self:
            if rec.state == "validated":
                continue
            if rec.state != "draft":
                raise UserError(_("Only Draft Fuel Tickets can be validated."))
            status, note = rec._evaluate_validation()
            if status == "error":
                rec._internal_write({"validation_state": "error", "validation_note": note})
                raise ValidationError(note)
            part = rec.tank_id.part_id if rec.tank_id else rec.fuel_type_id.part_id
            rec._internal_write({
                "state": "validated", "validation_state": status, "validation_note": note,
                "validated_by_id": self.env.user.id, "validated_at": fields.Datetime.now(),
                "part_id": part.id if part else False, "meter_type_snapshot": rec.meter_id.meter_type if rec.meter_id else False,
            })
        return True

    def action_reset_to_draft(self):
        self._require_user()
        for rec in self:
            if rec.state != "validated" or rec.picking_id or rec.meter_reading_id:
                raise UserError(_("Only a Validated ticket without controlled posting evidence can return to Draft."))
            rec._internal_write({"state": "draft", "validation_state": "pending", "validation_note": False, "validated_by_id": False, "validated_at": False})
        return True

    def action_tag(self):
        self._require_user()
        if self.filtered(lambda r: r.state not in {"draft", "validated"}):
            raise UserError(_("Only Draft/Validated Fuel Tickets can be tagged."))
        self.write({"tagged": True}); return True

    def action_untag(self):
        self._require_user()
        if self.filtered(lambda r: r.state not in {"draft", "validated"}):
            raise UserError(_("Only Draft/Validated Fuel Tickets can be untagged."))
        self.write({"tagged": False}); return True

    def action_cancel(self):
        self._require_user()
        for rec in self:
            if rec.state not in {"draft", "validated", "waiting_stock"}:
                raise UserError(_("Only Draft/Validated/Waiting Stock Fuel Tickets can be cancelled."))
            if rec.picking_id and rec.picking_id.state not in {"draft", "cancel"}:
                raise UserError(_("Cancel the linked Odoo Fuel Issue first."))
            rec._internal_write({"state": "cancelled", "tagged": False})
        return True

    def _warehouse(self):
        self.ensure_one()
        location = self.source_location_id or (self.tank_id and self.tank_id.stock_location_id)
        warehouse = location.warehouse_id if location else False
        warehouse = warehouse or self.company_id.fleetone_inventory_default_warehouse_id or self.env["stock.warehouse"].search([("company_id", "=", self.company_id.id)], limit=1)
        if not warehouse:
            raise UserError(_("No Odoo Warehouse is available for the Fuel Ticket company."))
        return warehouse

    def _prepare_tank_snapshot(self):
        self.ensure_one()
        if not self.tank_id:
            return False
        profile = self.env["fleetone.inventory.master"].get_or_create_controlled_profile(
            self.tank_id.part_id, self.tank_id.stock_location_id, token=_INVENTORY_MASTER_OWNER_TOKEN
        )
        if self.company_id.fleetone_fuel_prevent_negative_tank and profile.quantity_on_hand < self.quantity:
            raise ValidationError(_("Insufficient tank stock. On Hand is %.4f; ticket requires %.4f.") % (profile.quantity_on_hand, self.quantity))
        destination = self.company_id.fleetone_fuel_consumption_location_id or self._warehouse().out_type_id.default_location_dest_id
        if not destination or destination.usage == "internal":
            raise ValidationError(_("Configure a non-internal Fuel Consumption Location."))
        self._internal_write({
            "part_id": self.tank_id.part_id.id, "source_location_id": self.tank_id.stock_location_id.id,
            "consumption_location_id": destination.id, "inventory_master_id": profile.id,
            "quantity_before": profile.quantity_on_hand, "average_cost_before": profile.average_cost, "unit_cost": profile.average_cost,
        })
        return profile

    def _create_issue_picking(self):
        self.ensure_one()
        warehouse = self._warehouse()
        picking = self.env["stock.picking"].with_context(_fleetone_fuel_stock_link_token=_FUEL_STOCK_LINK_TOKEN).create({
            "picking_type_id": warehouse.out_type_id.id,
            "location_id": self.source_location_id.id, "location_dest_id": self.consumption_location_id.id,
            "origin": self.name, "fleetone_vehicle_id": self.vehicle_id.id,
            "fleetone_fuel_ticket_id": self.id, "fleetone_fuel_flow": "issue",
        })
        move = self.env["stock.move"].with_context(_fleetone_fuel_stock_link_token=_FUEL_STOCK_LINK_TOKEN).create({
            "name": self.fuel_type_id.display_name, "product_id": self.part_id.product_id.id,
            "product_uom_qty": self.quantity, "product_uom": self.uom_id.id, "price_unit": self.unit_cost,
            "picking_id": picking.id, "location_id": self.source_location_id.id, "location_dest_id": self.consumption_location_id.id,
            "fleetone_part_id": self.part_id.id, "fleetone_vehicle_id": self.vehicle_id.id,
            "fleetone_fuel_ticket_id": self.id, "fleetone_fuel_flow": "issue",
        })
        self._internal_write({"picking_id": picking.id, "stock_move_id": move.id})
        return picking

    def action_post(self):
        self._require_user()
        for rec in self:
            if rec.state == "posted":
                continue
            if rec.state == "draft":
                rec.action_validate()
            if rec.state == "waiting_stock":
                if not rec.picking_id or rec.picking_id.state != "done":
                    raise UserError(_("The linked Fuel Stock Issue is not Done."))
                rec._finalize_posting(); continue
            if rec.state != "validated":
                raise UserError(_("Only Draft/Validated Fuel Tickets can be posted."))
            if rec.tank_id:
                rec._prepare_tank_snapshot()
                picking = rec.picking_id or rec._create_issue_picking()
                if picking.state != "done":
                    result = picking.button_validate()
                    if isinstance(result, dict) or picking.state != "done":
                        rec._internal_write({"state": "waiting_stock"})
                        return result if isinstance(result, dict) else rec.action_open_picking()
                rec._finalize_posting()
            else:
                unit_cost = rec.external_unit_cost if rec.source_kind == "external_vendor" else (rec.tank_id.average_cost if rec.tank_id else rec.external_unit_cost)
                rec._internal_write({"unit_cost": unit_cost, "quantity_before": rec.tank_id.quantity_on_hand if rec.tank_id else 0.0, "quantity_after": rec.tank_id.quantity_on_hand if rec.tank_id else 0.0})
                rec._finalize_posting()
        return True

    def action_sync_stock_result(self):
        self._require_user()
        for rec in self:
            if rec.state == "waiting_stock":
                if not rec.picking_id or rec.picking_id.state != "done":
                    raise UserError(_("The Fuel Issue is not Done."))
                rec._finalize_posting()
            elif rec.state == "waiting_void_stock":
                if not rec.void_picking_id or rec.void_picking_id.state != "done":
                    raise UserError(_("The Fuel Void Return is not Done."))
                rec._finalize_void()
            else:
                raise UserError(_("This Fuel Ticket is not waiting for an Odoo Stock result."))
        return True

    def _ensure_meter_evidence(self):
        self.ensure_one()
        if self.meter_reading_id or not self.meter_id:
            return self.meter_reading_id
        reading = self.env["fleetone.vehicle.meter"].create_reading_from_source(
            self.vehicle_id, self.meter_reading_value, reading_date=self.transaction_date,
            source="fuel", reference=self.name, post=self.company_id.fleetone_fuel_post_meter_reading,
        )
        self._internal_write({"meter_reading_id": reading.id})
        return reading

    def _append_inventory_ledger(self, move, quantity, before, after, note=False):
        self.ensure_one()
        if not self.inventory_master_id or not move:
            return False
        return self.env["fleetone.inventory.transaction"].create_from_owner({
            "company_id": self.company_id.id, "transaction_date": fields.Datetime.now(), "transaction_type": "fuel",
            "part_id": self.part_id.id, "location_from_id": move.location_id.id, "location_to_id": move.location_dest_id.id,
            "quantity": quantity, "quantity_before": before, "quantity_after": after,
            "unit_cost": self.unit_cost, "cost_before": self.average_cost_before, "cost_after": self.unit_cost,
            "vehicle_id": self.vehicle_id.id, "picking_id": move.picking_id.id, "stock_move_id": move.id,
            "source_model": self._name, "source_res_id": self.id, "source_reference": self.name, "note": note,
        }, _LEDGER_CREATE_TOKEN)

    def _finalize_posting(self):
        self.ensure_one()
        if self.state == "posted":
            return True
        if self.picking_id and self.picking_id.state != "done":
            raise UserError(_("Fuel Issue must be Done before final posting."))
        profile = self.inventory_master_id
        after = profile.quantity_on_hand if profile else self.quantity_after
        if profile and self.stock_move_id:
            self._append_inventory_ledger(self.stock_move_id, -self.quantity, self.quantity_before, after, _("Fuel consumption issued to Unit %s") % self.vehicle_id.display_name)
        self._ensure_meter_evidence()
        values = self._compute_efficiency_payload()
        status, note = self._evaluate_validation()
        self._internal_write({
            **values, "quantity_after": after, "validation_state": status, "validation_note": note,
            "state": "posted", "tagged": False, "posted_by_id": self.env.user.id, "posted_at": fields.Datetime.now(),
        })
        return True

    def action_open_void_wizard(self):
        self.ensure_one(); self._require_manager()
        if self.state != "posted":
            raise UserError(_("Only Posted Fuel Tickets can be voided/reversed."))
        return {"type": "ir.actions.act_window", "name": _("Void / Reverse Fuel Ticket"), "res_model": "fleetone.fuel.void.wizard", "view_mode": "form", "target": "new", "context": {"default_ticket_id": self.id}}

    def _void_with_reason(self, reason):
        self.ensure_one(); self._require_manager()
        reason = (reason or "").strip()
        if not reason:
            raise ValidationError(_("A void/reversal reason is required."))
        if self.state != "posted":
            raise UserError(_("Only Posted Fuel Tickets can be voided."))
        if self.stock_move_id and self.picking_id and self.picking_id.state == "done":
            warehouse = self._warehouse()
            picking = self.env["stock.picking"].with_context(_fleetone_fuel_stock_link_token=_FUEL_STOCK_LINK_TOKEN).create({
                "picking_type_id": warehouse.in_type_id.id, "location_id": self.consumption_location_id.id,
                "location_dest_id": self.source_location_id.id, "origin": _("Void %s") % self.name,
                "fleetone_vehicle_id": self.vehicle_id.id, "fleetone_fuel_ticket_id": self.id, "fleetone_fuel_flow": "void_reversal",
            })
            move = self.env["stock.move"].with_context(_fleetone_fuel_stock_link_token=_FUEL_STOCK_LINK_TOKEN).create({
                "name": _("Fuel Void %s") % self.name, "product_id": self.part_id.product_id.id,
                "product_uom_qty": self.quantity, "product_uom": self.uom_id.id, "price_unit": self.unit_cost,
                "picking_id": picking.id, "location_id": self.consumption_location_id.id, "location_dest_id": self.source_location_id.id,
                "fleetone_part_id": self.part_id.id, "fleetone_vehicle_id": self.vehicle_id.id,
                "fleetone_fuel_ticket_id": self.id, "fleetone_fuel_flow": "void_reversal",
            })
            self._internal_write({"void_reason": reason, "void_picking_id": picking.id, "void_stock_move_id": move.id})
            result = picking.button_validate()
            if isinstance(result, dict) or picking.state != "done":
                self._internal_write({"state": "waiting_void_stock"})
                return result if isinstance(result, dict) else self.action_open_void_picking()
            return self._finalize_void()
        self._internal_write({"void_reason": reason, "state": "voided", "voided_by_id": self.env.user.id, "voided_at": fields.Datetime.now()})
        return True

    def _finalize_void(self):
        self.ensure_one()
        profile = self.inventory_master_id
        if self.void_stock_move_id and profile:
            self._append_inventory_ledger(self.void_stock_move_id, self.quantity, self.quantity_after, profile.quantity_on_hand, _("Void reversal of Fuel Ticket %s") % self.name)
        self._internal_write({"state": "voided", "voided_by_id": self.env.user.id, "voided_at": fields.Datetime.now()})
        return True

    def recalculate_efficiency(self):
        self._require_manager()
        for rec in self.filtered(lambda r: r.state in {"posted", "voided"}):
            values = rec._compute_efficiency_payload()
            status, note = rec._evaluate_validation()
            rec._internal_write({**values, "validation_state": status, "validation_note": note})
        return True

    @api.model
    def recover_ticket_sequence(self, vehicle, date_from=False, date_to=False):
        domain = [("vehicle_id", "=", vehicle.id), ("state", "in", ["posted", "voided"])]
        if date_from:
            domain.append(("transaction_date", ">=", date_from))
        if date_to:
            domain.append(("transaction_date", "<=", date_to))
        tickets = self.search(domain, order="transaction_date, id")
        tickets.recalculate_efficiency()
        return tickets

    @api.model
    def _cron_schedule_fuel_anomaly_reviews(self):
        days = max(int(self.env.company.fleetone_fuel_stale_review_days or 0), 0)
        if not days:
            return True
        cutoff = fields.Datetime.now() - timedelta(days=days)
        tickets = self.search([("state", "=", "posted"), ("anomaly", "=", True), ("posted_at", "<=", cutoff)])
        activity_type = self.env.ref("fleetone_fuel.mail_activity_type_fuel_review", raise_if_not_found=False)
        manager_group = self.env.ref("fleetone_fuel.group_fleetone_fuel_manager", raise_if_not_found=False)
        manager = manager_group.users.filtered(lambda u: not u.share)[:1] if manager_group else self.env.user
        if activity_type and manager:
            for ticket in tickets:
                existing = self.env["mail.activity"].search_count([
                    ("res_model", "=", ticket._name), ("res_id", "=", ticket.id), ("activity_type_id", "=", activity_type.id)
                ])
                if not existing:
                    ticket.activity_schedule(activity_type.id, user_id=manager.id, summary=_("Review Fuel anomaly"))
        return True

    def action_open_record(self):
        self.ensure_one(); return {"type": "ir.actions.act_window", "res_model": self._name, "res_id": self.id, "view_mode": "form"}
    def action_open_unit(self):
        self.ensure_one(); return {"type": "ir.actions.act_window", "res_model": "fleet.vehicle", "res_id": self.vehicle_id.id, "view_mode": "form"}
    def action_open_tank(self):
        self.ensure_one(); return {"type": "ir.actions.act_window", "res_model": "fleetone.fuel.tank", "res_id": self.tank_id.id, "view_mode": "form"} if self.tank_id else False
    def action_open_pump(self):
        self.ensure_one(); return {"type": "ir.actions.act_window", "res_model": "fleetone.fuel.pump", "res_id": self.pump_id.id, "view_mode": "form"} if self.pump_id else False
    def action_open_picking(self):
        self.ensure_one(); return {"type": "ir.actions.act_window", "res_model": "stock.picking", "res_id": self.picking_id.id, "view_mode": "form"} if self.picking_id else False
    def action_open_void_picking(self):
        self.ensure_one(); return {"type": "ir.actions.act_window", "res_model": "stock.picking", "res_id": self.void_picking_id.id, "view_mode": "form"} if self.void_picking_id else False
    def action_open_meter_reading(self):
        self.ensure_one(); return {"type": "ir.actions.act_window", "res_model": "fleetone.vehicle.meter.line", "res_id": self.meter_reading_id.id, "view_mode": "form"} if self.meter_reading_id else False
    def action_view_inventory_transactions(self):
        self.ensure_one(); return {"type": "ir.actions.act_window", "name": _("Fuel Inventory Transactions"), "res_model": "fleetone.inventory.transaction", "view_mode": "list,form", "domain": [("source_model", "=", self._name), ("source_res_id", "=", self.id)]}
    def action_view_documents(self):
        self.ensure_one(); return {"type": "ir.actions.act_window", "name": _("Fuel Evidence"), "res_model": "fleetone.document", "view_mode": "list,form", "domain": [("fuel_ticket_id", "=", self.id)], "context": {"default_document_scope": "fuel", "default_fuel_ticket_id": self.id}}

    def action_print_ticket(self):
        self.ensure_one()
        return self.env.ref("fleetone_fuel.action_report_fleetone_fuel_ticket").report_action(self)
