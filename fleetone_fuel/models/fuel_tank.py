


# -*- coding: utf-8 -*-
"""FleetWise Tank Code adapted to Odoo Stock + FleetOne Inventory authority."""

import re

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from odoo.addons.fleetone_inventory.models.inventory_master import _INVENTORY_MASTER_OWNER_TOKEN

_CODE_RE = re.compile(r"^[A-Z0-9][A-Z0-9_-]{0,31}$")


class FleetOneFuelTank(models.Model):
    _name = "fleetone.fuel.tank"
    _description = "FleetOne Fuel Tank"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "code, id"

    name = fields.Char(required=True, tracking=True, index=True)
    code = fields.Char(required=True, tracking=True, index=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True, tracking=True)
    state = fields.Selection([
        ("draft", "Draft"), ("active", "Active"), ("hold", "On Hold"), ("retired", "Retired")
    ], required=True, default="draft", copy=False, tracking=True, index=True)
    active = fields.Boolean(default=True, tracking=True)
    fuel_type_id = fields.Many2one(
        "fleetone.fuel.type", required=True, ondelete="restrict", tracking=True, index=True,
        domain="['&', ('active', '=', True), '|', ('company_id', '=', False), ('company_id', '=', company_id)]"
    )
    part_id = fields.Many2one("fleetone.part", required=True, ondelete="restrict", tracking=True, check_company=True)
    uom_id = fields.Many2one("uom.uom", related="fuel_type_id.uom_id", store=True, readonly=True)
    stock_location_id = fields.Many2one(
        "stock.location", string="Tank Stock Location", required=True, ondelete="restrict", tracking=True,
        domain="[('usage', '=', 'internal'), ('fleetone_inventory_enabled', '=', True), ('company_id', 'in', (False, company_id))]"
    )
    fleetone_location_id = fields.Many2one("fleetone.location", related="stock_location_id.fleetone_location_id", store=True, readonly=True)
    inventory_master_id = fields.Many2one("fleetone.inventory.master", compute="_compute_inventory_master", store=False)
    quantity_on_hand = fields.Float(compute="_compute_inventory_snapshot", digits="Product Unit")
    average_cost = fields.Float(compute="_compute_inventory_snapshot", digits="Product Price")
    inventory_value = fields.Monetary(compute="_compute_inventory_snapshot", currency_field="currency_id")
    currency_id = fields.Many2one("res.currency", related="company_id.currency_id", store=True, readonly=True)
    capacity = fields.Float(required=True, digits="Product Unit", tracking=True)
    reorder_level = fields.Float(digits="Product Unit", tracking=True)
    critical_level = fields.Float(digits="Product Unit", tracking=True)
    high_level = fields.Float(digits="Product Unit", tracking=True, help="Optional operating high level; zero uses tank capacity.")
    external_reference = fields.Char(index=True, tracking=True)
    notes = fields.Text()
    pump_ids = fields.One2many("fleetone.fuel.pump", "tank_id", string="Pumps")
    pump_count = fields.Integer(compute="_compute_counts")
    ticket_count = fields.Integer(compute="_compute_counts")
    receipt_count = fields.Integer(compute="_compute_counts")
    transaction_count = fields.Integer(compute="_compute_counts")
    level_percent = fields.Float(compute="_compute_level_status")
    level_status = fields.Selection([
        ("unknown", "Unknown"), ("critical", "Critical"), ("low", "Low"), ("normal", "Normal"), ("high", "High")
    ], compute="_compute_level_status", search="_search_level_status", store=False)

    _code_company_unique = models.Constraint("UNIQUE(code, company_id)", "Fuel Tank Code must be unique per company.")
    _capacity_positive = models.Constraint("CHECK(capacity > 0)", "Fuel Tank capacity must be greater than zero.")
    _levels_nonnegative = models.Constraint(
        "CHECK(reorder_level >= 0 AND critical_level >= 0 AND high_level >= 0)", "Fuel Tank levels cannot be negative."
    )

    @api.model
    def _normalize_code(self, value):
        return (value or "").strip().upper().replace(" ", "_")

    @api.model_create_multi
    def create(self, vals_list):
        vals_list = [{**vals, "code": self._normalize_code(vals.get("code"))} for vals in vals_list]
        return super().create(vals_list)

    def write(self, vals):
        vals = dict(vals)
        if "code" in vals:
            vals["code"] = self._normalize_code(vals.get("code"))
        identity = {"company_id", "code", "fuel_type_id", "part_id", "stock_location_id"}
        if identity.intersection(vals):
            for rec in self:
                has_history = self.env["fleetone.fuel.ticket"].search_count([("tank_id", "=", rec.id)], limit=1) or self.env["fleetone.fuel.tank.receipt"].search_count([("tank_id", "=", rec.id)], limit=1)
                if rec.state != "draft" or has_history:
                    raise AccessError(_("Fuel Tank identity fields are frozen after activation or operational history."))
        if self.filtered(lambda r: r.state == "retired") and set(vals) - {"active", "notes"}:
            raise AccessError(_("Retired Fuel Tanks are historical configuration and cannot be rewritten."))
        return super().write(vals)

    @api.constrains("code")
    def _check_code_format(self):
        for rec in self:
            if not _CODE_RE.fullmatch(rec.code or ""):
                raise ValidationError(_("Fuel Tank Code must use 1-32 uppercase letters, numbers, '-' or '_'."))

    @api.constrains("company_id", "fuel_type_id", "part_id", "stock_location_id", "capacity", "critical_level", "reorder_level", "high_level")
    def _check_business_integrity(self):
        for rec in self:
            if rec.fuel_type_id.company_id and rec.fuel_type_id.company_id != rec.company_id:
                raise ValidationError(_("Fuel Type must belong to the Fuel Tank company or be shared."))
            if rec.part_id.company_id != rec.company_id:
                raise ValidationError(_("Fuel Part must belong to the Fuel Tank company."))
            if rec.fuel_type_id.part_id and rec.fuel_type_id.part_id != rec.part_id:
                raise ValidationError(_("Fuel Tank Part must match the Fuel Type Inventory Part."))
            if not rec.part_id.uom_id._has_common_reference(rec.fuel_type_id.uom_id):
                raise ValidationError(_("Fuel Tank Part UoM must be compatible with the Fuel Type UoM."))
            if rec.stock_location_id.usage != "internal" or not rec.stock_location_id.fleetone_inventory_enabled:
                raise ValidationError(_("Fuel Tank Stock Location must be an enabled FleetOne internal inventory location."))
            if rec.stock_location_id.company_id and rec.stock_location_id.company_id != rec.company_id:
                raise ValidationError(_("Fuel Tank Stock Location must belong to the same company."))
            high = rec.high_level or rec.capacity
            if rec.critical_level > rec.reorder_level and rec.reorder_level:
                raise ValidationError(_("Critical Level cannot exceed Reorder Level."))
            if rec.reorder_level > high:
                raise ValidationError(_("Reorder Level cannot exceed the Tank high/capacity level."))
            if high > rec.capacity:
                raise ValidationError(_("Tank High Level cannot exceed Tank Capacity."))

    def _compute_inventory_master(self):
        Master = self.env["fleetone.inventory.master"]
        for rec in self:
            rec.inventory_master_id = Master.search([
                ("company_id", "=", rec.company_id.id), ("part_id", "=", rec.part_id.id),
                ("location_id", "=", rec.stock_location_id.id)
            ], limit=1) if rec.part_id and rec.stock_location_id else False

    def _compute_inventory_snapshot(self):
        for rec in self:
            profile = rec.inventory_master_id
            rec.quantity_on_hand = profile.quantity_on_hand if profile else 0.0
            rec.average_cost = profile.average_cost if profile else 0.0
            rec.inventory_value = rec.quantity_on_hand * rec.average_cost

    def _compute_level_status(self):
        for rec in self:
            qty = rec.quantity_on_hand
            rec.level_percent = (qty / rec.capacity * 100.0) if rec.capacity else 0.0
            high = rec.high_level or rec.capacity
            if not rec.capacity:
                rec.level_status = "unknown"
            elif rec.critical_level and qty <= rec.critical_level:
                rec.level_status = "critical"
            elif rec.reorder_level and qty <= rec.reorder_level:
                rec.level_status = "low"
            elif high and qty >= high:
                rec.level_status = "high"
            else:
                rec.level_status = "normal"


    @api.model
    def _search_level_status(self, operator, value):
        """Make live stock-derived level status usable in Odoo search filters."""
        if operator not in {"=", "!=", "in", "not in"}:
            raise ValidationError(_("Unsupported Fuel Tank level-status search operator: %s") % operator)
        wanted = set(value if isinstance(value, (list, tuple, set)) else [value])
        matching = self.browse()
        for tank in self.search([]):
            if tank.level_status in wanted:
                matching |= tank
        domain = [("id", "in", matching.ids)]
        return [("id", "not in", matching.ids)] if operator in {"!=", "not in"} else domain

    def _compute_counts(self):
        Ticket = self.env["fleetone.fuel.ticket"]
        Receipt = self.env["fleetone.fuel.tank.receipt"]
        Ledger = self.env["fleetone.inventory.transaction"]
        for rec in self:
            rec.pump_count = len(rec.pump_ids)
            rec.ticket_count = Ticket.search_count([("tank_id", "=", rec.id)])
            rec.receipt_count = Receipt.search_count([("tank_id", "=", rec.id)])
            rec.transaction_count = Ledger.search_count([("source_model", "in", ["fleetone.fuel.ticket", "fleetone.fuel.tank.receipt"]), ("location_id", "=", rec.stock_location_id.id), ("part_id", "=", rec.part_id.id)])

    def action_activate(self):
        if not self.env.user.has_group("fleetone_fuel.group_fleetone_fuel_manager"):
            raise AccessError(_("FleetOne Fuel Manager access is required."))
        for rec in self:
            if not rec.company_id.fleetone_link_fuel_with_inventory:
                raise ValidationError(_("Enable Link Fuel Tanks with Inventory before activating a managed Fuel Tank."))
            self.env["fleetone.inventory.master"].get_or_create_controlled_profile(
                rec.part_id, rec.stock_location_id, token=_INVENTORY_MASTER_OWNER_TOKEN
            )
            rec.write({"state": "active", "active": True})
        return True

    def action_hold(self):
        if not self.env.user.has_group("fleetone_fuel.group_fleetone_fuel_manager"):
            raise AccessError(_("FleetOne Fuel Manager access is required."))
        self.write({"state": "hold"})
        return True

    def action_retire(self):
        if not self.env.user.has_group("fleetone_fuel.group_fleetone_fuel_manager"):
            raise AccessError(_("FleetOne Fuel Manager access is required."))
        for rec in self:
            if self.env["fleetone.fuel.ticket"].search_count([("tank_id", "=", rec.id), ("state", "in", ["draft", "validated", "waiting_stock"])]):
                raise UserError(_("Resolve open Fuel Tickets before retiring this Tank."))
            rec.write({"state": "retired", "active": False})
        return True

    def action_open_update_tank_wizard(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Update Tank"), "res_model": "fleetone.fuel.update.tank.wizard", "view_mode": "form", "target": "new", "context": {"default_tank_id": self.id}}

    def action_view_pumps(self):
        self.ensure_one(); return {"type": "ir.actions.act_window", "name": _("Fuel Pumps"), "res_model": "fleetone.fuel.pump", "view_mode": "list,form", "domain": [("tank_id", "=", self.id)], "context": {"default_tank_id": self.id}}
    def action_view_tickets(self):
        self.ensure_one(); return {"type": "ir.actions.act_window", "name": _("Fuel Tickets"), "res_model": "fleetone.fuel.ticket", "view_mode": "list,form", "domain": [("tank_id", "=", self.id)]}
    def action_view_receipts(self):
        self.ensure_one(); return {"type": "ir.actions.act_window", "name": _("Tank Receipts"), "res_model": "fleetone.fuel.tank.receipt", "view_mode": "list,form", "domain": [("tank_id", "=", self.id)]}
    def action_open_inventory_profile(self):
        self.ensure_one()
        profile = self.inventory_master_id or self.env["fleetone.inventory.master"].get_or_create_controlled_profile(self.part_id, self.stock_location_id, token=_INVENTORY_MASTER_OWNER_TOKEN)
        return {"type": "ir.actions.act_window", "res_model": "fleetone.inventory.master", "res_id": profile.id, "view_mode": "form"}
    def action_view_inventory_transactions(self):
        self.ensure_one(); return {"type": "ir.actions.act_window", "name": _("Fuel Inventory Transactions"), "res_model": "fleetone.inventory.transaction", "view_mode": "list,form", "domain": [("transaction_type", "=", "fuel"), ("part_id", "=", self.part_id.id), ("location_id", "=", self.stock_location_id.id)]}
