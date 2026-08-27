# -*- coding: utf-8 -*-
"""FleetOne Tool Kit master and requirement lines.

This file preserves the Tracker-era Tool Kit public contract while making the
model a maintainable Odoo 19 setup master. A Tool Kit describes required tool
items; serialized custody is created only by Tool Assignment.
"""
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

from .common import require_tool_manager, require_tool_user, require_tool_viewer


class FleetOneToolKit(models.Model):
    _name = "fleetone.tool.kit"
    _description = "FleetOne Tool Kit"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, code, name, id"
    _rec_name = "name"

    # ------------------------------------------------------------------
    # Tracker #11 published handoff — 30 fields retained by owner #31
    # ------------------------------------------------------------------
    name = fields.Char(required=True, tracking=True, index=True)
    code = fields.Char(required=True, default="New", copy=False, readonly=True, tracking=True, index=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one(
        "res.company", required=True, default=lambda self: self.env.company,
        index=True, tracking=True, ondelete="restrict",
    )
    currency_id = fields.Many2one(
        "res.currency", related="company_id.currency_id", store=True, readonly=True,
    )
    active = fields.Boolean(default=True, tracking=True)
    state = fields.Selection(
        [("draft", "Draft"), ("active", "Active"), ("retired", "Retired")],
        default="draft", required=True, readonly=True, copy=False, tracking=True, index=True,
    )
    owner_type = fields.Selection(
        [("generic", "Generic / Role"), ("employee", "Employee"), ("vehicle", "Unit")],
        default="generic", required=True, tracking=True,
    )
    employee_id = fields.Many2one(
        "hr.employee", string="Employee", ondelete="restrict", tracking=True,
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle", string="Unit", ondelete="restrict", tracking=True,
        domain="[('company_id', '=', company_id)]",
    )
    is_default = fields.Boolean(default=False, tracking=True)
    effective_date = fields.Date(tracking=True, index=True)
    expiration_date = fields.Date(tracking=True, index=True)
    mandatory_assignment = fields.Boolean(
        default=False, tracking=True,
        help="When enabled, assignments using this kit must satisfy mandatory kit requirements before issue.",
    )
    allow_partial_assignment = fields.Boolean(
        default=True, tracking=True,
        help="Allow the custody document to be issued while optional kit requirements remain incomplete.",
    )
    auto_prepare_assignment = fields.Boolean(
        default=True, tracking=True,
        help="Load serialized tools explicitly referenced on kit lines into a new Tool Assignment.",
    )
    note = fields.Text()
    line_ids = fields.One2many("fleetone.tool.kit.line", "tool_kit_id", string="Kit Requirements", copy=True)
    total_line_count = fields.Integer(compute="_compute_line_stats")
    active_line_count = fields.Integer(compute="_compute_line_stats")
    mandatory_line_count = fields.Integer(compute="_compute_line_stats")
    total_required_quantity = fields.Float(compute="_compute_line_stats")
    kit_readiness_state = fields.Selection(
        [("empty", "Empty"), ("incomplete", "Incomplete"), ("ready", "Ready"), ("expired", "Expired")],
        compute="_compute_kit_readiness_state",
    )
    tool_assignment_count = fields.Integer(compute="_compute_related_counts")
    active_tool_assignment_count = fields.Integer(compute="_compute_related_counts")
    prepared_for_assignment_flow = fields.Boolean(compute="_compute_preparation_flags")
    prepared_for_employee_bridge = fields.Boolean(compute="_compute_preparation_flags")
    prepared_for_vehicle_bridge = fields.Boolean(compute="_compute_preparation_flags")
    prepared_for_reporting = fields.Boolean(compute="_compute_preparation_flags")

    _uniq_tool_kit_code_company = models.Constraint(
        "UNIQUE(code, company_id)", "Tool Kit Code must be unique per company."
    )

    # ------------------------------------------------------------------
    # Tracker #11 published method contract — names retained
    # ------------------------------------------------------------------
    @api.depends("code", "name")
    def _compute_display_name(self):
        for kit in self:
            kit.display_name = f"[{kit.code}] {kit.name}" if kit.code and kit.code != "New" else kit.name

    @api.model
    def _generate_code_from_name(self):
        return self.env["ir.sequence"].next_by_code("fleetone.tool.kit") or "New"

    @api.depends("line_ids", "line_ids.active", "line_ids.is_mandatory", "line_ids.required_quantity")
    def _compute_line_stats(self):
        for kit in self:
            lines = kit.line_ids
            active_lines = lines.filtered("active")
            kit.total_line_count = len(lines)
            kit.active_line_count = len(active_lines)
            kit.mandatory_line_count = len(active_lines.filtered("is_mandatory"))
            kit.total_required_quantity = sum(active_lines.mapped("required_quantity"))

    @api.depends("line_ids", "line_ids.active", "line_ids.required_quantity", "line_ids.minimum_quantity", "expiration_date", "state")
    def _compute_kit_readiness_state(self):
        today = fields.Date.context_today(self)
        for kit in self:
            lines = kit.line_ids.filtered("active")
            if kit.expiration_date and kit.expiration_date < today:
                kit.kit_readiness_state = "expired"
            elif not lines:
                kit.kit_readiness_state = "empty"
            elif any(line.required_quantity <= 0 or line.minimum_quantity <= 0 for line in lines):
                kit.kit_readiness_state = "incomplete"
            else:
                kit.kit_readiness_state = "ready"

    @api.depends("line_ids", "employee_id", "vehicle_id", "owner_type", "state")
    def _compute_preparation_flags(self):
        for kit in self:
            kit.prepared_for_assignment_flow = bool(kit.state == "active" and kit.line_ids.filtered("active"))
            kit.prepared_for_employee_bridge = bool(kit.owner_type in ("generic", "employee"))
            kit.prepared_for_vehicle_bridge = bool(kit.owner_type in ("generic", "vehicle"))
            kit.prepared_for_reporting = True

    def _tool_assignment_model_exists(self):
        return "fleetone.tool.assignment" in self.env

    def _tool_assignment_supports_state(self):
        return self._tool_assignment_model_exists() and "state" in self.env["fleetone.tool.assignment"]._fields

    def _tool_assignment_supports_tool_kit(self):
        return self._tool_assignment_model_exists() and "tool_kit_id" in self.env["fleetone.tool.assignment"]._fields

    def _tool_inventory_model_exists(self):
        return "fleetone.tool.inventory" in self.env

    def _tool_inventory_supports_code(self):
        return self._tool_inventory_model_exists() and "code" in self.env["fleetone.tool.inventory"]._fields

    def _tool_inventory_supports_name(self):
        return self._tool_inventory_model_exists() and "name" in self.env["fleetone.tool.inventory"]._fields

    @api.depends("state")
    def _compute_related_counts(self):
        Assignment = self.env["fleetone.tool.assignment"]
        for kit in self:
            domain = [("tool_kit_id", "=", kit.id)]
            kit.tool_assignment_count = Assignment.search_count(domain)
            kit.active_tool_assignment_count = Assignment.search_count(domain + [("state", "=", "issued")])

    @api.constrains("code")
    def _check_code(self):
        for kit in self:
            if not kit.code or not kit.code.strip():
                raise ValidationError(_("Tool Kit Code is required."))

    @api.constrains("effective_date", "expiration_date")
    def _check_effective_dates(self):
        for kit in self:
            if kit.effective_date and kit.expiration_date and kit.expiration_date < kit.effective_date:
                raise ValidationError(_("Tool Kit Expiration Date cannot precede Effective Date."))

    @api.constrains("owner_type", "employee_id", "vehicle_id", "company_id")
    def _check_owner_scope(self):
        for kit in self:
            if kit.owner_type == "employee" and not kit.employee_id:
                raise ValidationError(_("Employee-owned Tool Kits require an Employee."))
            if kit.owner_type == "vehicle" and not kit.vehicle_id:
                raise ValidationError(_("Unit-owned Tool Kits require a Unit."))
            if kit.owner_type == "generic" and (kit.employee_id or kit.vehicle_id):
                raise ValidationError(_("Generic Tool Kits cannot be tied to an Employee or Unit."))
            if kit.employee_id and kit.employee_id.company_id and kit.employee_id.company_id != kit.company_id:
                raise ValidationError(_("Tool Kit and Employee must belong to the same company."))
            if kit.vehicle_id and kit.vehicle_id.company_id != kit.company_id:
                raise ValidationError(_("Tool Kit and Unit must belong to the same company."))

    @api.constrains("is_default", "owner_type", "employee_id", "vehicle_id", "company_id")
    def _check_single_default_scope(self):
        for kit in self.filtered("is_default"):
            domain = [
                ("id", "!=", kit.id), ("is_default", "=", True), ("active", "=", True),
                ("company_id", "=", kit.company_id.id), ("owner_type", "=", kit.owner_type),
            ]
            if kit.owner_type == "employee":
                domain.append(("employee_id", "=", kit.employee_id.id))
            elif kit.owner_type == "vehicle":
                domain.append(("vehicle_id", "=", kit.vehicle_id.id))
            if self.search_count(domain):
                raise ValidationError(_("Only one active default Tool Kit is allowed for the selected scope."))

    @api.onchange("owner_type")
    def _onchange_owner_type(self):
        for kit in self:
            if kit.owner_type != "employee":
                kit.employee_id = False
            if kit.owner_type != "vehicle":
                kit.vehicle_id = False

    @api.onchange("employee_id")
    def _onchange_employee_id(self):
        for kit in self:
            if kit.employee_id:
                kit.owner_type = "employee"
                kit.vehicle_id = False
                if kit.employee_id.company_id:
                    kit.company_id = kit.employee_id.company_id

    @api.onchange("vehicle_id")
    def _onchange_vehicle_id(self):
        for kit in self:
            if kit.vehicle_id:
                kit.owner_type = "vehicle"
                kit.employee_id = False
                kit.company_id = kit.vehicle_id.company_id

    @api.onchange("is_default")
    def _onchange_is_default(self):
        return

    def _prepare_tool_assignment_defaults(self):
        self.ensure_one()
        values = {
            "default_company_id": self.company_id.id,
            "default_tool_kit_id": self.id,
        }
        if self.employee_id:
            values["default_employee_id"] = self.employee_id.id
        if self.vehicle_id:
            values["default_vehicle_id"] = self.vehicle_id.id
        return values

    def _prepare_tool_kit_payload(self):
        self.ensure_one()
        return {
            "tool_kit_id": self.id,
            "code": self.code,
            "name": self.name,
            "company_id": self.company_id.id,
            "owner_type": self.owner_type,
            "employee_id": self.employee_id.id if self.employee_id else False,
            "vehicle_id": self.vehicle_id.id if self.vehicle_id else False,
            "state": self.state,
            "mandatory_assignment": self.mandatory_assignment,
            "allow_partial_assignment": self.allow_partial_assignment,
            "line_count": self.active_line_count,
            "required_quantity": self.total_required_quantity,
        }

    def action_activate_kit(self):
        require_tool_manager(self.env)
        for kit in self:
            if kit.state != "draft":
                raise UserError(_("Only Draft Tool Kits can be activated."))
            if not kit.line_ids.filtered("active"):
                raise UserError(_("Add at least one active Tool Kit requirement before activation."))
            kit.with_context(_fleetone_tool_kit_state_write=True).write({"state": "active"})
        return True

    def action_reset_to_draft(self):
        require_tool_manager(self.env)
        for kit in self:
            if kit.state != "active":
                raise UserError(_("Only Active Tool Kits can return to Draft."))
            if kit.active_tool_assignment_count:
                raise UserError(_("Close active Tool Assignments before returning this Tool Kit to Draft."))
            kit.with_context(_fleetone_tool_kit_state_write=True).write({"state": "draft"})
        return True

    def action_retire_kit(self):
        require_tool_manager(self.env)
        for kit in self:
            if kit.active_tool_assignment_count:
                raise UserError(_("Close active Tool Assignments before retiring this Tool Kit."))
            kit.with_context(_fleetone_tool_kit_state_write=True).write({"state": "retired", "active": False})
        return True

    def action_open_tool_assignments(self):
        self.ensure_one()
        require_tool_viewer(self.env)
        return {
            "type": "ir.actions.act_window", "name": _("Tool Assignments"),
            "res_model": "fleetone.tool.assignment", "view_mode": "list,form,kanban,calendar,pivot,graph",
            "domain": [("tool_kit_id", "=", self.id)], "context": self._prepare_tool_assignment_defaults(),
        }

    def action_open_employee(self):
        self.ensure_one(); require_tool_viewer(self.env)
        if not self.employee_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Employee"), "res_model": "hr.employee", "res_id": self.employee_id.id, "view_mode": "form"}

    def action_open_vehicle(self):
        self.ensure_one(); require_tool_viewer(self.env)
        if not self.vehicle_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Unit"), "res_model": "fleet.vehicle", "res_id": self.vehicle_id.id, "view_mode": "form"}

    @api.model_create_multi
    def create(self, vals_list):
        require_tool_manager(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if vals.get("state", "draft") != "draft":
                raise ValidationError(_("Tool Kits must be created in Draft."))
            if vals.get("code", "New") == "New":
                vals["code"] = self._generate_code_from_name()
            prepared.append(vals)
        records = super().create(prepared)
        records._check_owner_scope()
        records._check_single_default_scope()
        return records

    def write(self, vals):
        vals = dict(vals)
        require_tool_manager(self.env)
        if "state" in vals and not self.env.context.get("_fleetone_tool_kit_state_write"):
            raise UserError(_("Tool Kit Status can only be changed through workflow actions."))
        if vals.get("active") is False and any(kit.state == "active" for kit in self) and not self.env.context.get("_fleetone_tool_kit_state_write"):
            raise UserError(_("Use Retire Tool Kit instead of archiving an Active Tool Kit directly."))
        if any(kit.state == "retired" for kit in self) and set(vals) - {"note", "active"}:
            raise UserError(_("Retired Tool Kits are locked; only Notes/Archive may be changed."))
        result = super().write(vals)
        self._check_owner_scope()
        self._check_single_default_scope()
        return result

    def action_issue_kit(self):
        self.ensure_one(); require_tool_user(self.env)
        if self.state != "active":
            raise UserError(_("Only an Active Tool Kit can be issued."))
        context = self._prepare_tool_assignment_defaults()
        context["default_tool_kit_id"] = self.id
        return {
            "type": "ir.actions.act_window", "name": _("Issue Standard Tool Kit"),
            "res_model": "fleetone.tool.quick.issue.wizard", "view_mode": "form", "target": "new",
            "context": context,
        }

    @api.model
    def name_search(self, name="", domain=None, operator="ilike", limit=100):
        domain = list(domain or [])
        if name:
            domain = ["|", ("code", operator, name), ("name", operator, name)] + domain
        return self.search(domain, limit=limit).name_get()


class FleetOneToolKitLine(models.Model):
    _name = "fleetone.tool.kit.line"
    _description = "FleetOne Tool Kit Requirement"
    _order = "sequence, id"

    # Tracker #11 published 14-field contract.
    tool_kit_id = fields.Many2one("fleetone.tool.kit", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one(related="tool_kit_id.company_id", store=True, readonly=True, index=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    tool_inventory_id = fields.Many2one(
        "fleetone.tool.inventory", string="Reference Serialized Tool", ondelete="restrict",
        domain="[('company_id', '=', company_id), ('active', '=', True)]",
        help="Optional exact serialized tool. Leave empty for a generic kit requirement.",
    )
    item_code_snapshot = fields.Char(required=True, index=True)
    item_name_snapshot = fields.Char(required=True)
    required_quantity = fields.Float(default=1.0, required=True)
    minimum_quantity = fields.Float(default=1.0, required=True)
    is_mandatory = fields.Boolean(default=True)
    note = fields.Text()
    prepared_for_assignment_line = fields.Boolean(compute="_compute_preparation_flags")
    prepared_for_inventory_check = fields.Boolean(compute="_compute_preparation_flags")

    @api.depends("item_code_snapshot", "item_name_snapshot", "required_quantity")
    def _compute_display_name(self):
        for line in self:
            base = line.item_name_snapshot or line.item_code_snapshot or _("Tool Requirement")
            line.display_name = f"{base} × {line.required_quantity:g}"

    @api.depends("active", "item_code_snapshot", "item_name_snapshot", "required_quantity", "minimum_quantity")
    def _compute_preparation_flags(self):
        for line in self:
            ready = bool(line.active and line.item_code_snapshot and line.item_name_snapshot and line.required_quantity > 0)
            line.prepared_for_assignment_line = ready
            line.prepared_for_inventory_check = ready

    @api.constrains("item_code_snapshot", "item_name_snapshot", "tool_inventory_id")
    def _check_minimum_identification(self):
        for line in self:
            if not line.tool_inventory_id and not (line.item_code_snapshot and line.item_name_snapshot):
                raise ValidationError(_("A Tool Kit requirement needs a serialized Tool reference or code/name description."))

    @api.constrains("required_quantity", "minimum_quantity")
    def _check_quantities(self):
        for line in self:
            if line.required_quantity <= 0:
                raise ValidationError(_("Required Quantity must be greater than zero."))
            if line.minimum_quantity <= 0:
                raise ValidationError(_("Minimum Quantity must be greater than zero."))
            if line.minimum_quantity > line.required_quantity:
                raise ValidationError(_("Minimum Quantity cannot exceed Required Quantity."))

    @api.onchange("tool_inventory_id")
    def _onchange_tool_inventory_id(self):
        for line in self:
            tool = line.tool_inventory_id
            if tool:
                line.item_code_snapshot = tool.code
                line.item_name_snapshot = tool.name

    def action_open_tool(self):
        self.ensure_one(); require_tool_viewer(self.env)
        if not self.tool_inventory_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Serialized Tool"), "res_model": "fleetone.tool.inventory", "res_id": self.tool_inventory_id.id, "view_mode": "form"}

    @api.model_create_multi
    def create(self, vals_list):
        require_tool_manager(self.env)
        for vals in vals_list:
            kit = self.env["fleetone.tool.kit"].browse(vals.get("tool_kit_id"))
            if kit and kit.state != "draft":
                raise UserError(_("Tool Kit requirements can be added only while the Tool Kit is Draft."))
        return super().create(vals_list)

    def write(self, vals):
        require_tool_manager(self.env)
        if any(line.tool_kit_id.state != "draft" for line in self):
            raise UserError(_("Published Tool Kit requirements are locked. Return the Tool Kit to Draft before editing."))
        return super().write(vals)

    def unlink(self):
        require_tool_manager(self.env)
        if any(line.tool_kit_id.state != "draft" for line in self):
            raise UserError(_("Published Tool Kit requirements are locked. Return the Tool Kit to Draft before deleting."))
        return super().unlink()

    def _prepare_tool_kit_line_payload(self):
        self.ensure_one()
        return {
            "tool_kit_line_id": self.id,
            "tool_inventory_id": self.tool_inventory_id.id if self.tool_inventory_id else False,
            "item_code": self.item_code_snapshot,
            "item_name": self.item_name_snapshot,
            "required_quantity": self.required_quantity,
            "minimum_quantity": self.minimum_quantity,
            "mandatory": self.is_mandatory,
        }
