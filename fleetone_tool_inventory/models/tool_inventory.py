# -*- coding: utf-8 -*-
"""Canonical serialized Tool Inventory asset and lifecycle control."""
from datetime import timedelta

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    internal_context,
    is_internal_tool_operation,
    require_tool_manager,
    require_tool_user,
    require_tool_viewer,
)


class FleetOneToolInventory(models.Model):
    _name = "fleetone.tool.inventory"
    _description = "FleetOne Tool Inventory"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "code, name, id"
    _rec_name = "name"

    # ------------------------------------------------------------------
    # Tracker #11 published handoff — owner-safe fields retained by #30
    # ------------------------------------------------------------------
    name = fields.Char(required=True, tracking=True, index=True)
    code = fields.Char(required=True, default="New", copy=False, readonly=True, tracking=True, index=True)
    active = fields.Boolean(default=True, tracking=True)
    company_id = fields.Many2one(
        "res.company", required=True, default=lambda self: self.env.company,
        index=True, tracking=True, ondelete="restrict",
    )
    currency_id = fields.Many2one(
        "res.currency", related="company_id.currency_id", store=True, readonly=True,
    )
    category = fields.Selection(
        [
            ("hand", "Hand Tool"), ("power", "Power Tool"),
            ("diagnostic", "Diagnostic"), ("measurement", "Measurement / Meter"),
            ("it", "Computer / IT"), ("safety", "Safety Equipment"),
            ("other", "Other"),
        ],
        default="other", required=True, tracking=True, index=True,
        help="Historical FleetOne tool category contract. Detailed policy is configured in Tool Category.",
    )
    ownership_type = fields.Selection(
        [("owned", "Owned"), ("leased", "Leased"), ("rented", "Rented"),
         ("customer", "Customer-Owned"), ("other", "Other")],
        default="owned", required=True, tracking=True,
    )
    tool_type = fields.Selection(
        [("hand_tool", "Hand Tool"), ("power_tool", "Power Tool"),
         ("diagnostic", "Diagnostic Tool"), ("meter", "Meter / Measurement"),
         ("computer", "Computer / IT"), ("safety", "Safety Equipment"),
         ("other", "Other")],
        default="other", required=True, tracking=True,
    )
    criticality = fields.Selection(
        [("low", "Low"), ("normal", "Normal"), ("high", "High"), ("critical", "Critical")],
        default="normal", required=True, tracking=True, index=True,
    )
    serial_number = fields.Char(tracking=True, index=True, copy=False)
    asset_tag = fields.Char(tracking=True, index=True, copy=False)
    manufacturer = fields.Char(tracking=True)
    brand = fields.Char(tracking=True)
    model_ref = fields.Char(string="Model", tracking=True)
    specification = fields.Text()
    notes = fields.Text()
    state = fields.Selection(
        [
            ("draft", "Draft"), ("available", "Available"), ("assigned", "Assigned"),
            ("maintenance", "Maintenance"), ("lost", "Lost"), ("retired", "Retired"),
        ],
        default="draft", required=True, readonly=True, copy=False, tracking=True, index=True,
    )
    condition_state = fields.Selection(
        [("new", "New"), ("good", "Good"), ("fair", "Fair"),
         ("damaged", "Damaged"), ("unserviceable", "Unserviceable"), ("lost", "Lost")],
        default="good", required=True, tracking=True, index=True,
    )
    in_service_date = fields.Date(tracking=True, index=True)
    purchase_date = fields.Date(tracking=True)
    purchase_price = fields.Monetary(currency_field="currency_id", tracking=True)
    replacement_cost = fields.Monetary(currency_field="currency_id", tracking=True)
    residual_value = fields.Monetary(currency_field="currency_id", tracking=True)
    invoice_reference = fields.Char(tracking=True)
    vendor_name = fields.Char(tracking=True, help="Historical vendor-name snapshot retained for evidence.")
    warranty_expiry_date = fields.Date(tracking=True, index=True)
    maintenance_due_date = fields.Date(tracking=True, index=True)
    calibration_due_date = fields.Date(tracking=True, index=True)
    last_inspection_date = fields.Date(readonly=True, copy=False, index=True)
    lost_date = fields.Date(readonly=True, copy=False, index=True)
    retirement_date = fields.Date(readonly=True, copy=False, index=True)
    requires_serial_scan = fields.Boolean(default=True, tracking=True)

    # Assignment snapshots are scalar/M2O-to-predecessor identities only. The
    # actual Tool Assignment relation itself belongs to #31 and is deliberately
    # not declared here.
    current_assignment_start = fields.Datetime(compute="_compute_current_assignment_snapshot")
    current_employee_id = fields.Many2one("hr.employee", compute="_compute_current_assignment_snapshot", search="_search_current_employee_id")
    current_vehicle_id = fields.Many2one("fleet.vehicle", compute="_compute_current_assignment_snapshot", search="_search_current_vehicle_id")
    current_holder_name = fields.Char(compute="_compute_current_holder_name")
    assignment_count = fields.Integer(compute="_compute_assignment_stats")
    open_assignment_count = fields.Integer(compute="_compute_assignment_stats")
    is_assigned = fields.Boolean(compute="_compute_is_assigned")
    is_tool_kit_member = fields.Boolean(compute="_compute_assignment_stats")
    can_be_assigned = fields.Boolean(compute="_compute_can_be_assigned")
    is_high_risk_tool = fields.Boolean(compute="_compute_risk_flags")
    is_overdue_calibration = fields.Boolean(compute="_compute_due_flags")
    is_overdue_maintenance = fields.Boolean(compute="_compute_due_flags")
    is_warranty_expired = fields.Boolean(compute="_compute_due_flags")

    # ------------------------------------------------------------------
    # Addon #30 owned enterprise fields
    # ------------------------------------------------------------------
    category_id = fields.Many2one(
        "fleetone.tool.category", string="Tool Category", ondelete="restrict", tracking=True,
        domain="[('active','=',True), '|', ('company_id','=',False), ('company_id','=',company_id)]",
    )
    product_id = fields.Many2one(
        "product.product", string="Product Reference", ondelete="restrict", tracking=True,
        help="Optional standard Odoo product reference; Tool Inventory remains the serialized asset authority.",
    )
    lot_id = fields.Many2one(
        "stock.lot", string="Serial / Lot Reference", ondelete="restrict", tracking=True,
        domain="[('product_id','=',product_id)]",
    )
    stock_location_id = fields.Many2one(
        "stock.location", string="Storage Location", ondelete="restrict", tracking=True, index=True,
        domain="[('usage','=','internal'), '|', ('company_id','=',False), ('company_id','=',company_id)]",
    )
    fleetone_location_id = fields.Many2one(
        "fleetone.location", string="Operational Location", ondelete="restrict", tracking=True, index=True,
        domain="['|', ('company_id','=',False), ('company_id','=',company_id)]",
    )
    vendor_id = fields.Many2one(
        "fleetone.vendor", string="FleetOne Vendor", ondelete="restrict", tracking=True,
    )
    cost_code_id = fields.Many2one("fleetone.cost.code", string="Cost Code", ondelete="restrict", tracking=True)
    barcode = fields.Char(index=True, copy=False, tracking=True)
    image_1920 = fields.Image(max_width=1920, max_height=1920)
    responsible_user_id = fields.Many2one(
        "res.users", required=True, default=lambda self: self.env.user,
        string="Responsible", ondelete="restrict", tracking=True,
    )
    movement_ids = fields.One2many("fleetone.tool.movement", "tool_id", readonly=True, copy=False)
    inspection_ids = fields.One2many("fleetone.tool.inspection", "tool_id", readonly=True, copy=False)
    calibration_ids = fields.One2many("fleetone.tool.calibration", "tool_id", readonly=True, copy=False)
    event_ids = fields.One2many("fleetone.tool.event", "tool_id", readonly=True, copy=False)
    movement_count = fields.Integer(compute="_compute_owned_counts")
    inspection_count = fields.Integer(compute="_compute_owned_counts")
    calibration_count = fields.Integer(compute="_compute_owned_counts")
    event_count = fields.Integer(compute="_compute_owned_counts")
    last_movement_id = fields.Many2one("fleetone.tool.movement", readonly=True, copy=False)
    last_movement_datetime = fields.Datetime(readonly=True, copy=False, index=True)
    next_inspection_date = fields.Date(compute="_compute_next_inspection_date")

    _uniq_tool_code_company = models.Constraint(
        "UNIQUE(code, company_id)", "Tool Code must be unique per company."
    )
    _uniq_tool_serial_company = models.Constraint(
        "UNIQUE(serial_number, company_id)", "Tool Serial Number must be unique per company."
    )
    _uniq_tool_asset_company = models.Constraint(
        "UNIQUE(asset_tag, company_id)", "Tool Asset Tag must be unique per company."
    )
    _uniq_tool_barcode_company = models.Constraint(
        "UNIQUE(barcode, company_id)", "Tool Barcode must be unique per company."
    )

    # ------------------------------------------------------------------
    # Tracker #11 method contract — all historical names retained
    # ------------------------------------------------------------------
    def _compute_display_name(self):
        """Retained historical helper; Odoo's display_name remains canonical."""
        for tool in self:
            tool.display_name = f"[{tool.code}] {tool.name}" if tool.code else tool.name

    @api.model
    def _next_tool_code(self):
        return self.env["ir.sequence"].next_by_code("fleetone.tool.inventory") or "New"

    @api.model
    def _generate_code(self):
        return self._next_tool_code()

    @api.model
    def _tool_assignment_model_exists(self):
        return "fleetone.tool.assignment" in self.env

    def _assignment_domain(self):
        """Build a best-effort #31 domain without introducing a reverse dependency."""
        self.ensure_one()
        if not self._tool_assignment_model_exists():
            return []
        Assignment = self.env["fleetone.tool.assignment"]
        if "tool_inventory_id" in Assignment._fields:
            return [("tool_inventory_id", "=", self.id)]
        if "tool_inventory_ids" in Assignment._fields:
            return [("tool_inventory_ids", "in", self.id)]
        if "tool_id" in Assignment._fields and Assignment._fields["tool_id"].comodel_name == self._name:
            return [("tool_id", "=", self.id)]
        return []

    def _get_open_assignments(self):
        self.ensure_one()
        if not self._tool_assignment_model_exists():
            return self.env["fleetone.tool.inventory"].browse()
        Assignment = self.env["fleetone.tool.assignment"]
        domain = self._assignment_domain()
        if not domain:
            return Assignment.browse()
        if "state" in Assignment._fields:
            selection = dict(Assignment._fields["state"].selection or []) if not callable(Assignment._fields["state"].selection) else {}
            candidate = [key for key in ("active", "assigned", "open", "issued") if not selection or key in selection]
            if candidate:
                domain.append(("state", "in", candidate))
        elif "return_datetime" in Assignment._fields:
            domain.append(("return_datetime", "=", False))
        elif "end_datetime" in Assignment._fields:
            domain.append(("end_datetime", "=", False))
        elif "active" in Assignment._fields:
            domain.append(("active", "=", True))
        return Assignment.search(domain)

    def _has_open_assignment(self):
        self.ensure_one()
        return bool(self._get_open_assignments())

    def _compute_assignment_stats(self):
        for tool in self:
            if not tool._tool_assignment_model_exists():
                tool.assignment_count = 0
                tool.open_assignment_count = 0
                tool.is_tool_kit_member = False
                continue
            Assignment = self.env["fleetone.tool.assignment"]
            domain = tool._assignment_domain()
            if not domain:
                tool.assignment_count = 0
                tool.open_assignment_count = 0
            else:
                tool.assignment_count = Assignment.search_count(domain)
                tool.open_assignment_count = len(tool._get_open_assignments())
            kit_member = False
            for field_name in ("tool_kit_id", "kit_id"):
                if field_name in Assignment._fields and domain:
                    kit_member = bool(Assignment.search(domain + [(field_name, "!=", False)], limit=1))
                    break
            tool.is_tool_kit_member = kit_member

    @api.model
    def _search_current_assignment_resource(self, field_name, operator, value):
        if not self._tool_assignment_model_exists():
            return [("id", "=", 0)] if operator not in ("!=", "not in") else [("id", "!=", 0)]
        Assignment = self.env["fleetone.tool.assignment"]
        assignment_field = next((name for name in ({"employee": ("employee_id", "holder_employee_id"), "vehicle": ("vehicle_id", "unit_id")}[field_name]) if name in Assignment._fields), None)
        tool_field = next((name for name in ("tool_inventory_id", "tool_inventory_ids", "tool_id") if name in Assignment._fields and getattr(Assignment._fields[name], "comodel_name", None) == self._name), None)
        if not assignment_field or not tool_field:
            return [("id", "=", 0)]
        assignments = Assignment.search([(assignment_field, operator, value)])
        tool_ids = assignments.mapped(tool_field).ids
        return [("id", "in", tool_ids)]

    def _search_current_employee_id(self, operator, value):
        return self._search_current_assignment_resource("employee", operator, value)

    def _search_current_vehicle_id(self, operator, value):
        return self._search_current_assignment_resource("vehicle", operator, value)

    def _compute_current_assignment_snapshot(self):
        for tool in self:
            tool.current_assignment_start = False
            tool.current_employee_id = False
            tool.current_vehicle_id = False
            open_assignment = tool._get_open_assignments()[:1]
            if not open_assignment or open_assignment._name == self._name:
                continue
            for field_name in ("assignment_datetime", "start_datetime", "issue_datetime", "date_start"):
                if field_name in open_assignment._fields:
                    tool.current_assignment_start = open_assignment[field_name]
                    break
            for field_name in ("employee_id", "holder_employee_id"):
                if field_name in open_assignment._fields:
                    tool.current_employee_id = open_assignment[field_name]
                    break
            for field_name in ("vehicle_id", "unit_id"):
                if field_name in open_assignment._fields:
                    vehicle = open_assignment[field_name]
                    if vehicle and vehicle._name == "fleet.vehicle":
                        tool.current_vehicle_id = vehicle
                    break

    @api.depends("current_employee_id", "current_vehicle_id")
    def _compute_current_holder_name(self):
        for tool in self:
            labels = []
            if tool.current_employee_id:
                labels.append(tool.current_employee_id.display_name)
            if tool.current_vehicle_id:
                labels.append(tool.current_vehicle_id.display_name)
            tool.current_holder_name = " / ".join(labels) if labels else False

    def _compute_is_assigned(self):
        for tool in self:
            tool.is_assigned = tool._has_open_assignment()

    @api.depends("state", "condition_state", "active", "calibration_due_date", "maintenance_due_date")
    def _compute_can_be_assigned(self):
        today = fields.Date.context_today(self)
        for tool in self:
            tool.can_be_assigned = bool(
                tool.active
                and tool.state == "available"
                and tool.condition_state not in ("damaged", "unserviceable", "lost")
                and (not tool.calibration_due_date or tool.calibration_due_date >= today)
                and (not tool.maintenance_due_date or tool.maintenance_due_date >= today)
            )

    @api.depends("criticality", "condition_state")
    def _compute_risk_flags(self):
        for tool in self:
            tool.is_high_risk_tool = tool.criticality in ("high", "critical") or tool.condition_state in ("damaged", "unserviceable")

    @api.depends("calibration_due_date", "maintenance_due_date", "warranty_expiry_date", "state")
    def _compute_due_flags(self):
        today = fields.Date.context_today(self)
        for tool in self:
            tool.is_overdue_calibration = bool(tool.calibration_due_date and tool.calibration_due_date < today and tool.state != "retired")
            tool.is_overdue_maintenance = bool(tool.maintenance_due_date and tool.maintenance_due_date < today and tool.state != "retired")
            tool.is_warranty_expired = bool(tool.warranty_expiry_date and tool.warranty_expiry_date < today)

    @api.onchange("name")
    def _onchange_name_set_code(self):
        # Code is sequence-controlled at create; onchange intentionally avoids
        # reserving sequence numbers merely by opening a form.
        return False

    @api.onchange("manufacturer", "brand", "model_ref")
    def _onchange_manufacturer_brand_model(self):
        return False

    @api.constrains("serial_number", "requires_serial_scan", "category_id")
    def _check_serial_number(self):
        for tool in self:
            requires = tool.requires_serial_scan or bool(tool.category_id and tool.category_id.requires_serial)
            if requires and tool.state != "draft" and not (tool.serial_number or "").strip():
                raise ValidationError(_("A Serial Number is required before this Tool can leave Draft."))

    @api.constrains("purchase_price", "replacement_cost", "residual_value")
    def _check_amounts_non_negative(self):
        for tool in self:
            if min(tool.purchase_price, tool.replacement_cost, tool.residual_value) < 0:
                raise ValidationError(_("Purchase Price, Replacement Cost and Residual Value cannot be negative."))

    @api.constrains("purchase_date", "in_service_date", "warranty_expiry_date", "lost_date", "retirement_date")
    def _check_lifecycle_dates(self):
        for tool in self:
            if tool.purchase_date and tool.in_service_date and tool.in_service_date < tool.purchase_date:
                raise ValidationError(_("In Service Date cannot be earlier than Purchase Date."))
            if tool.warranty_expiry_date and tool.purchase_date and tool.warranty_expiry_date < tool.purchase_date:
                raise ValidationError(_("Warranty Expiry Date cannot be earlier than Purchase Date."))
            if tool.retirement_date and tool.in_service_date and tool.retirement_date < tool.in_service_date:
                raise ValidationError(_("Retirement Date cannot be earlier than In Service Date."))
            if tool.lost_date and tool.purchase_date and tool.lost_date < tool.purchase_date:
                raise ValidationError(_("Lost Date cannot be earlier than Purchase Date."))

    @api.constrains("state", "condition_state")
    def _check_state_condition_consistency(self):
        for tool in self:
            if tool.state == "lost" and tool.condition_state != "lost":
                raise ValidationError(_("A Lost Tool must have Lost condition."))
            if tool.condition_state == "lost" and tool.state != "lost":
                raise ValidationError(_("Lost condition is valid only while Tool state is Lost."))
            if tool.state == "available" and tool.condition_state == "unserviceable":
                raise ValidationError(_("An Unserviceable Tool cannot be Available."))

    def _check_state_vs_assignment(self):
        for tool in self:
            has_assignment = tool._has_open_assignment()
            if tool.state == "assigned" and not has_assignment and tool._tool_assignment_model_exists():
                raise ValidationError(_("Assigned state requires an open Tool Assignment owned by fleetone_tool."))
            if tool.state in ("available", "maintenance", "lost", "retired") and has_assignment:
                raise ValidationError(_("Close the open Tool Assignment before changing this Tool to the selected state."))
        return True

    def _sync_current_assignment_from_history(self):
        """#31 compatibility hook: refresh scalar state without owning #31 relations."""
        for tool in self:
            has_open = tool._has_open_assignment()
            if has_open and tool.state == "available":
                tool._internal_write({"state": "assigned"})
            elif not has_open and tool.state == "assigned":
                tool._internal_write({"state": "available"})
        return True

    def _prepare_tool_snapshot_vals(self):
        self.ensure_one()
        return {
            "tool_inventory_id": self.id,
            "tool_code": self.code,
            "tool_name": self.name,
            "serial_number": self.serial_number,
            "asset_tag": self.asset_tag,
            "company_id": self.company_id.id,
            "state": self.state,
            "condition_state": self.condition_state,
            "stock_location_id": self.stock_location_id.id if self.stock_location_id else False,
            "fleetone_location_id": self.fleetone_location_id.id if self.fleetone_location_id else False,
        }

    def _prepare_assignment_default_vals(self):
        self.ensure_one()
        return {
            "default_tool_inventory_id": self.id,
            "default_company_id": self.company_id.id,
        }

    def _prepare_retirement_vals(self):
        self.ensure_one()
        return {"state": "retired", "retirement_date": fields.Date.context_today(self), "active": False}

    def _after_assignment_opened(self, assignment):
        for tool in self:
            if tool.state not in ("available", "assigned"):
                raise ValidationError(_("Only an Available Tool can be assigned."))
            tool._internal_write({"state": "assigned"})
            tool._create_event("assignment", _("Tool Assignment opened."), source=assignment, old_state="available", new_state="assigned")
        return True

    def _after_assignment_closed(self, assignment):
        for tool in self:
            if not tool._has_open_assignment() and tool.state == "assigned":
                tool._internal_write({"state": "available"})
            tool._create_event("assignment", _("Tool Assignment closed."), source=assignment, old_state="assigned", new_state=tool.state)
        return True

    # ------------------------------------------------------------------
    # Addon #30 computes, CRUD and evidence helpers
    # ------------------------------------------------------------------
    @api.depends("movement_ids", "inspection_ids", "calibration_ids", "event_ids")
    def _compute_owned_counts(self):
        for tool in self:
            tool.movement_count = len(tool.movement_ids)
            tool.inspection_count = len(tool.inspection_ids)
            tool.calibration_count = len(tool.calibration_ids)
            tool.event_count = len(tool.event_ids)

    @api.depends("last_inspection_date", "category_id", "category_id.inspection_interval_days")
    def _compute_next_inspection_date(self):
        for tool in self:
            if tool.last_inspection_date and tool.category_id and tool.category_id.inspection_interval_days:
                tool.next_inspection_date = tool.last_inspection_date + timedelta(days=tool.category_id.inspection_interval_days)
            else:
                tool.next_inspection_date = False

    @api.constrains("company_id", "category_id", "stock_location_id", "fleetone_location_id", "vendor_id")
    def _check_company_scope(self):
        for tool in self:
            if tool.category_id and tool.category_id.company_id and tool.category_id.company_id != tool.company_id:
                raise ValidationError(_("Tool Category must be shared or belong to the Tool company."))
            if tool.stock_location_id and tool.stock_location_id.company_id and tool.stock_location_id.company_id != tool.company_id:
                raise ValidationError(_("Storage Location must be shared or belong to the Tool company."))
            if tool.fleetone_location_id and tool.fleetone_location_id.company_id and tool.fleetone_location_id.company_id != tool.company_id:
                raise ValidationError(_("Operational Location must be shared or belong to the Tool company."))
            if tool.vendor_id and "company_id" in tool.vendor_id._fields and tool.vendor_id.company_id and tool.vendor_id.company_id != tool.company_id:
                raise ValidationError(_("FleetOne Vendor must belong to the Tool company."))

    @api.model_create_multi
    def create(self, vals_list):
        require_tool_user(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if vals.get("state", "draft") != "draft":
                raise AccessError(_("Tools must be created in Draft."))
            if vals.get("code") in (False, "New", None):
                vals["code"] = self._next_tool_code()
            if vals.get("serial_number"):
                vals["serial_number"] = str(vals["serial_number"]).strip()
            if vals.get("asset_tag"):
                vals["asset_tag"] = str(vals["asset_tag"]).strip()
            if vals.get("barcode"):
                vals["barcode"] = str(vals["barcode"]).strip()
            prepared.append(vals)
        records = super().create(prepared)
        records._check_company_scope()
        for tool in records:
            tool._create_event("created", _("Tool Inventory record created."))
        return records

    def write(self, vals):
        vals = dict(vals)
        internal = is_internal_tool_operation(self.env)
        if not internal:
            require_tool_user(self.env)
            protected = {
                "state", "lost_date", "retirement_date", "last_inspection_date",
                "last_movement_id", "last_movement_datetime",
            }
            if protected.intersection(vals):
                raise AccessError(_("Tool lifecycle/evidence fields can only be changed through controlled actions."))
            if any(tool.state == "retired" for tool in self) and set(vals) - {"notes"}:
                raise AccessError(_("Retired Tool records are immutable evidence; only Notes can be appended."))
            if any(tool.state == "assigned" for tool in self) and {"company_id", "serial_number", "asset_tag", "stock_location_id"}.intersection(vals):
                raise AccessError(_("Assigned Tool identity/storage cannot be changed outside the Tool Assignment workflow."))
        for key in ("serial_number", "asset_tag", "barcode"):
            if key in vals and vals[key]:
                vals[key] = str(vals[key]).strip()
        result = super().write(vals)
        self._check_company_scope()
        if not internal and vals:
            for tool in self:
                tool._create_event("updated", _("Tool details updated: %s") % ", ".join(sorted(vals)))
        return result

    def unlink(self):
        require_tool_manager(self.env)
        for tool in self:
            if tool.state != "draft" or tool.event_count > 1 or tool.movement_ids or tool.inspection_ids or tool.calibration_ids:
                raise UserError(_("Only an unused Draft Tool may be deleted. Archive/retire historical assets instead."))
        return super().unlink()

    def name_get(self):
        return [(tool.id, f"[{tool.code}] {tool.name}" if tool.code else tool.name) for tool in self]

    @api.model
    def name_search(self, name="", domain=None, operator="ilike", limit=100):
        domain = list(domain or [])
        if name:
            domain = ["|", "|", ("name", operator, name), ("code", operator, name), ("serial_number", operator, name)] + domain
        return self.search(domain, limit=limit).name_get()

    def _internal_write(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def _create_event(self, event_type, summary, *, details=None, source=None, old_state=None, new_state=None):
        self.ensure_one()
        values = {
            "tool_id": self.id,
            "company_id": self.company_id.id,
            "event_type": event_type,
            "event_datetime": fields.Datetime.now(),
            "user_id": self.env.user.id,
            "summary": summary,
            "details": details,
            "source_model": source._name if source else False,
            "source_record_id": source.id if source else False,
            "old_state": old_state,
            "new_state": new_state,
        }
        return self.env["fleetone.tool.event"].sudo().with_context(**internal_context()).create(values)

    def _move_storage(self, to_stock_location, to_fleetone_location, reason, *, movement_type="transfer", movement_datetime=None):
        self.ensure_one()
        require_tool_user(self.env)
        if self.state in ("assigned", "lost", "retired"):
            raise UserError(_("Assigned, Lost or Retired Tools cannot be moved through storage transfer."))
        if not reason or not str(reason).strip():
            raise ValidationError(_("Movement Reason is required."))
        if to_stock_location and to_stock_location.company_id and to_stock_location.company_id != self.company_id:
            raise ValidationError(_("Destination Storage Location belongs to another company."))
        if to_fleetone_location and to_fleetone_location.company_id and to_fleetone_location.company_id != self.company_id:
            raise ValidationError(_("Destination Operational Location belongs to another company."))
        move = self.env["fleetone.tool.movement"].sudo().with_context(**internal_context()).create({
            "tool_id": self.id,
            "company_id": self.company_id.id,
            "movement_datetime": movement_datetime or fields.Datetime.now(),
            "movement_type": movement_type,
            "from_stock_location_id": self.stock_location_id.id if self.stock_location_id else False,
            "to_stock_location_id": to_stock_location.id if to_stock_location else False,
            "from_fleetone_location_id": self.fleetone_location_id.id if self.fleetone_location_id else False,
            "to_fleetone_location_id": to_fleetone_location.id if to_fleetone_location else False,
            "reason": str(reason).strip(),
            "user_id": self.env.user.id,
        })
        self._internal_write({
            "stock_location_id": to_stock_location.id if to_stock_location else False,
            "fleetone_location_id": to_fleetone_location.id if to_fleetone_location else False,
            "last_movement_id": move.id,
            "last_movement_datetime": move.movement_datetime,
        })
        self._create_event("movement", _("Storage movement %(movement)s posted.", movement=move.name), source=move)
        return move

    # ------------------------------------------------------------------
    # Historical lifecycle actions + additive enterprise actions
    # ------------------------------------------------------------------
    def action_set_available(self):
        require_tool_user(self.env)
        for tool in self:
            if tool.state not in ("draft", "maintenance"):
                raise UserError(_("Only Draft or Maintenance Tools can be made Available."))
            if tool.condition_state in ("damaged", "unserviceable", "lost"):
                raise ValidationError(_("Repair or update Tool condition before making it Available."))
            old = tool.state
            vals = {"state": "available"}
            if not tool.in_service_date:
                vals["in_service_date"] = fields.Date.context_today(tool)
            if tool.category_id and tool.category_id.requires_serial and not tool.serial_number:
                raise ValidationError(_("This Tool Category requires a Serial Number."))
            tool._internal_write(vals)
            tool._create_event("state", _("Tool made Available."), old_state=old, new_state="available")
        return True

    def action_set_maintenance(self):
        require_tool_user(self.env)
        for tool in self:
            if tool.state in ("assigned", "lost", "retired"):
                raise UserError(_("Close assignment/recover the Tool before placing it in Maintenance."))
            old = tool.state
            tool._internal_write({"state": "maintenance"})
            tool._create_event("state", _("Tool placed in Maintenance."), old_state=old, new_state="maintenance")
        return True

    def action_mark_lost(self):
        require_tool_manager(self.env)
        for tool in self:
            if tool.state in ("assigned", "retired"):
                raise UserError(_("Close the current Tool Assignment before marking the Tool Lost."))
            old = tool.state
            tool._internal_write({"state": "lost", "condition_state": "lost", "lost_date": fields.Date.context_today(tool)})
            tool._create_event("state", _("Tool marked Lost."), old_state=old, new_state="lost")
        return True

    def action_recover_lost(self):
        require_tool_manager(self.env)
        for tool in self:
            if tool.state != "lost":
                raise UserError(_("Only Lost Tools can be recovered."))
            tool._internal_write({"state": "maintenance", "condition_state": "fair", "lost_date": False})
            tool._create_event("state", _("Lost Tool recovered and placed in Maintenance."), old_state="lost", new_state="maintenance")
        return True

    def action_retire(self):
        require_tool_manager(self.env)
        for tool in self:
            if tool.state == "assigned" or tool._has_open_assignment():
                raise UserError(_("Close the open Tool Assignment before retirement."))
            if tool.state == "retired":
                continue
            old = tool.state
            tool._internal_write(tool._prepare_retirement_vals())
            tool._create_event("state", _("Tool retired and archived."), old_state=old, new_state="retired")
        return True

    def action_reset_to_draft(self):
        require_tool_manager(self.env)
        for tool in self:
            if tool.state not in ("available", "maintenance"):
                raise UserError(_("Only Available or Maintenance Tools can return to Draft."))
            if tool.movement_ids or tool._has_open_assignment():
                raise UserError(_("Tool lifecycle evidence exists; Reset to Draft is no longer allowed."))
            old = tool.state
            tool._internal_write({"state": "draft"})
            tool._create_event("state", _("Tool reset to Draft."), old_state=old, new_state="draft")
        return True

    def action_refresh_assignment_snapshot(self):
        require_tool_viewer(self.env)
        self._sync_current_assignment_from_history()
        return {"type": "ir.actions.client", "tag": "display_notification", "params": {"title": _("Tool Assignment"), "message": _("Assignment snapshot refreshed from the installed Tool owner."), "type": "success", "sticky": False}}

    def action_open_assignment_history(self):
        self.ensure_one(); require_tool_viewer(self.env)
        if not self._tool_assignment_model_exists():
            return self._missing_tool_owner_notification()
        domain = self._assignment_domain()
        return {"type": "ir.actions.act_window", "name": _("Tool Assignments"), "res_model": "fleetone.tool.assignment", "view_mode": "list,form", "domain": domain or [("id", "=", 0)], "context": self._prepare_assignment_default_vals()}

    def action_open_current_assignment(self):
        self.ensure_one(); require_tool_viewer(self.env)
        if not self._tool_assignment_model_exists():
            return self._missing_tool_owner_notification()
        assignment = self._get_open_assignments()[:1]
        if not assignment:
            return self.action_open_assignment_history()
        return {"type": "ir.actions.act_window", "name": _("Current Tool Assignment"), "res_model": assignment._name, "res_id": assignment.id, "view_mode": "form", "target": "current"}

    def _missing_tool_owner_notification(self):
        return {"type": "ir.actions.client", "tag": "display_notification", "params": {"title": _("Tool Assignment"), "message": _("Tool Kit and formal Tool Assignment are owned by addon #31 fleetone_tool and are not installed yet."), "type": "info", "sticky": False}}

    def action_open_move_wizard(self):
        self.ensure_one(); require_tool_user(self.env)
        return {"type": "ir.actions.act_window", "name": _("Move Tool Storage"), "res_model": "fleetone.tool.move.wizard", "view_mode": "form", "target": "new", "context": {"default_tool_id": self.id, "default_to_stock_location_id": self.stock_location_id.id if self.stock_location_id else False, "default_to_fleetone_location_id": self.fleetone_location_id.id if self.fleetone_location_id else False}}

    def action_open_inspection_wizard(self):
        self.ensure_one(); require_tool_user(self.env)
        return {"type": "ir.actions.act_window", "name": _("Record Tool Inspection"), "res_model": "fleetone.tool.inspection.wizard", "view_mode": "form", "target": "new", "context": {"default_tool_id": self.id}}

    def action_open_calibration_wizard(self):
        self.ensure_one(); require_tool_user(self.env)
        return {"type": "ir.actions.act_window", "name": _("Record Tool Calibration"), "res_model": "fleetone.tool.calibration.wizard", "view_mode": "form", "target": "new", "context": {"default_tool_id": self.id}}

    def _open_related(self, name, model, domain, view_mode="list,form"):
        self.ensure_one(); require_tool_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": name, "res_model": model, "view_mode": view_mode, "domain": domain, "context": {"default_tool_id": self.id}}

    def action_view_movements(self):
        return self._open_related(_("Tool Movements"), "fleetone.tool.movement", [("tool_id", "=", self.id)], "list,form,pivot,graph")

    def action_view_inspections(self):
        return self._open_related(_("Tool Inspections"), "fleetone.tool.inspection", [("tool_id", "=", self.id)], "list,form,calendar")

    def action_view_calibrations(self):
        return self._open_related(_("Tool Calibrations"), "fleetone.tool.calibration", [("tool_id", "=", self.id)], "list,form,calendar")

    def action_view_events(self):
        return self._open_related(_("Tool Audit Events"), "fleetone.tool.event", [("tool_id", "=", self.id)])

    def action_open_employee(self):
        self.ensure_one(); require_tool_viewer(self.env)
        if not self.current_employee_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Employee"), "res_model": "hr.employee", "res_id": self.current_employee_id.id, "view_mode": "form", "target": "current"}

    def action_open_vehicle(self):
        self.ensure_one(); require_tool_viewer(self.env)
        if not self.current_vehicle_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Unit"), "res_model": "fleet.vehicle", "res_id": self.current_vehicle_id.id, "view_mode": "form", "target": "current"}

    def action_print_asset_card(self):
        self.ensure_one(); require_tool_viewer(self.env)
        return self.env.ref("fleetone_tool_inventory.action_report_tool_asset_card").report_action(self)

    def action_print_label(self):
        self.ensure_one(); require_tool_viewer(self.env)
        return self.env.ref("fleetone_tool_inventory.action_report_tool_label").report_action(self)

    @api.model
    def _cron_review_due_tools(self):
        today = fields.Date.context_today(self)
        due = self.search([
            ("active", "=", True), ("state", "not in", ("retired", "lost")),
            "|", ("maintenance_due_date", "<", today), ("calibration_due_date", "<", today),
        ])
        activity_type = self.env.ref("fleetone_tool_inventory.mail_activity_type_tool_due_review", raise_if_not_found=False)
        if not activity_type:
            return True
        model_id = self.env["ir.model"]._get_id(self._name)
        Activity = self.env["mail.activity"]
        for tool in due:
            if Activity.search_count([("res_model_id", "=", model_id), ("res_id", "=", tool.id), ("activity_type_id", "=", activity_type.id), ("user_id", "=", tool.responsible_user_id.id)]):
                continue
            tool.activity_schedule(activity_type_id=activity_type.id, user_id=tool.responsible_user_id.id, summary=_("Tool due review"), note=_("Review overdue maintenance/calibration before operational use."))
        return True
