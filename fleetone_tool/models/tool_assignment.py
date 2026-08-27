# -*- coding: utf-8 -*-
"""FleetOne Tool Assignment / custody header and controlled lifecycle."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    internal_context,
    is_internal_tool_assignment_operation,
    require_tool_manager,
    require_tool_user,
    require_tool_viewer,
)


class FleetOneToolAssignment(models.Model):
    _name = "fleetone.tool.assignment"
    _description = "FleetOne Tool Assignment"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "issue_datetime desc, planned_issue_datetime desc, id desc"
    _rec_name = "name"

    # Identity / ownership
    name = fields.Char(string="Tool Assignment No.", required=True, default="New", copy=False, readonly=True, index=True, tracking=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True, tracking=True, ondelete="restrict")
    active = fields.Boolean(default=True, tracking=True)
    responsible_user_id = fields.Many2one("res.users", string="Custody Owner", required=True, default=lambda self: self.env.user, ondelete="restrict", tracking=True, domain="[('share', '=', False)]")
    priority = fields.Selection([("0", "Normal"), ("1", "Important"), ("2", "Urgent"), ("3", "Critical")], default="0", tracking=True)
    external_reference = fields.Char(index=True, tracking=True)

    _uniq_tool_assignment_name_company = models.Constraint(
        "UNIQUE(name, company_id)", "Tool Assignment Number must be unique per company."
    )

    # FleetWise holder scope: Employee and/or Unit.
    employee_id = fields.Many2one(
        "hr.employee", string="Employee", ondelete="restrict", tracking=True, index=True,
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
    )
    vehicle_id = fields.Many2one(
        "fleet.vehicle", string="Unit", ondelete="restrict", tracking=True, index=True,
        domain="[('company_id', '=', company_id)]",
    )
    driver_id = fields.Many2one(
        "fleetone.driver", string="Driver", ondelete="restrict", tracking=True, index=True,
        domain="[('company_id', '=', company_id), ('active', '=', True)]",
        help="Optional FleetOne Driver provenance. Employee remains the FleetWise person-holder identity.",
    )
    holder_name = fields.Char(compute="_compute_holder_name", store=True, index=True)

    # Optional predecessor provenance. These are references only; lifecycle
    # authority remains with Assignment, Trip and Workshop owners.
    operational_assignment_id = fields.Many2one(
        "fleetone.assignment", string="Operational Assignment", ondelete="restrict", tracking=True, index=True,
        domain="[('company_id', '=', company_id), ('state', 'in', ('approved', 'active', 'on_hold', 'done'))]",
    )
    trip_id = fields.Many2one(
        "fleetone.trip", string="Trip", ondelete="restrict", tracking=True, index=True,
        domain="[('company_id', '=', company_id), ('state', '!=', 'cancelled')]",
    )
    workshop_order_id = fields.Many2one(
        "fleetone.workshop.order", string="Workshop Order", ondelete="restrict", tracking=True, index=True,
        domain="[('company_id', '=', company_id), ('state', '!=', 'cancelled')]",
    )
    tracker_unit_id = fields.Many2one("fleetone.tracker.unit", string="Tracker Unit", compute="_compute_tracker_unit", store=True, index=True)

    # Standard Tool Kit and actual serialized custody lines.
    tool_kit_id = fields.Many2one(
        "fleetone.tool.kit", string="Standard Tool Kit", ondelete="restrict", tracking=True, index=True,
        domain="[('company_id', '=', company_id), ('state', '=', 'active'), ('active', '=', True)]",
    )
    line_ids = fields.One2many("fleetone.tool.assignment.line", "assignment_id", string="Serialized Tools", copy=True)
    tool_inventory_ids = fields.Many2many(
        "fleetone.tool.inventory", "fo_tool_asg_inv_rel", "assignment_id", "tool_id",
        string="All Serialized Tools", compute="_compute_tool_inventory_ids", store=True,
        help="All serialized tools ever listed on this custody document. Current custody is line-state aware.",
    )
    event_ids = fields.One2many("fleetone.tool.assignment.event", "assignment_id", string="Immutable Event History", readonly=True, copy=False)

    # Planning / evidence
    planned_issue_datetime = fields.Datetime(default=fields.Datetime.now, required=True, tracking=True, index=True)
    issue_datetime = fields.Datetime(readonly=True, copy=False, tracking=True, index=True)
    assignment_datetime = fields.Datetime(related="issue_datetime", store=True, readonly=True, index=True)
    expected_return_datetime = fields.Datetime(tracking=True, index=True)
    return_datetime = fields.Datetime(readonly=True, copy=False, tracking=True, index=True)
    issued_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    returned_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    notes = fields.Text()
    handover_note = fields.Text(readonly=True, copy=False)
    cancel_reason = fields.Text(readonly=True, copy=False)

    state = fields.Selection(
        [("draft", "Draft"), ("issued", "Issued"), ("returned", "Returned"), ("cancelled", "Cancelled")],
        default="draft", required=True, readonly=True, copy=False, tracking=True, index=True,
    )

    # Operational metrics
    line_count = fields.Integer(compute="_compute_counts")
    issued_line_count = fields.Integer(compute="_compute_counts")
    returned_line_count = fields.Integer(compute="_compute_counts")
    missing_line_count = fields.Integer(compute="_compute_counts")
    event_count = fields.Integer(compute="_compute_counts")
    overdue_line_count = fields.Integer(compute="_compute_counts")
    completion_percent = fields.Float(compute="_compute_counts")
    is_overdue = fields.Boolean(compute="_compute_is_overdue", search="_search_is_overdue")
    kit_completion_percent = fields.Float(compute="_compute_kit_completion")
    kit_requirements_complete = fields.Boolean(compute="_compute_kit_completion")

    @api.depends("employee_id", "employee_id.name", "vehicle_id", "vehicle_id.name")
    def _compute_holder_name(self):
        for assignment in self:
            parts = []
            if assignment.employee_id:
                parts.append(assignment.employee_id.display_name)
            if assignment.vehicle_id:
                parts.append(assignment.vehicle_id.display_name)
            assignment.holder_name = " / ".join(parts) if parts else _("Unassigned")

    @api.depends("vehicle_id")
    def _compute_tracker_unit(self):
        Tracker = self.env["fleetone.tracker.unit"]
        for assignment in self:
            assignment.tracker_unit_id = Tracker.search([("vehicle_id", "=", assignment.vehicle_id.id)], limit=1) if assignment.vehicle_id else False

    @api.depends("line_ids", "line_ids.tool_inventory_id")
    def _compute_tool_inventory_ids(self):
        for assignment in self:
            assignment.tool_inventory_ids = assignment.line_ids.mapped("tool_inventory_id")

    @api.depends("line_ids", "line_ids.state", "line_ids.is_overdue", "event_ids")
    def _compute_counts(self):
        for assignment in self:
            lines = assignment.line_ids
            assignment.line_count = len(lines)
            assignment.issued_line_count = len(lines.filtered(lambda line: line.state == "issued"))
            assignment.returned_line_count = len(lines.filtered(lambda line: line.state == "returned"))
            assignment.missing_line_count = len(lines.filtered(lambda line: line.state == "missing"))
            assignment.event_count = len(assignment.event_ids)
            assignment.overdue_line_count = len(lines.filtered("is_overdue"))
            terminal = len(lines.filtered(lambda line: line.state in ("returned", "missing", "cancelled")))
            assignment.completion_percent = terminal * 100.0 / len(lines) if lines else 0.0

    @api.depends("state", "expected_return_datetime", "line_ids.state", "line_ids.expected_return_datetime")
    def _compute_is_overdue(self):
        now = fields.Datetime.now()
        for assignment in self:
            header_overdue = bool(assignment.state == "issued" and assignment.expected_return_datetime and assignment.expected_return_datetime < now)
            assignment.is_overdue = bool(header_overdue or assignment.line_ids.filtered("is_overdue"))

    @api.model
    def _search_is_overdue(self, operator, value):
        if operator not in ("=", "!="):
            raise NotImplementedError(_("Overdue supports only '=' and '!=' searches."))
        want = bool(value)
        if operator == "!=":
            want = not want
        now = fields.Datetime.now()
        overdue = [
            ("state", "=", "issued"),
            "|", ("expected_return_datetime", "<", now),
            ("line_ids.is_overdue", "=", True),
        ]
        if want:
            return overdue
        ids = self.search(overdue).ids
        return [("id", "not in", ids)]

    @api.depends("tool_kit_id", "tool_kit_id.line_ids", "tool_kit_id.line_ids.active", "tool_kit_id.line_ids.required_quantity", "tool_kit_id.line_ids.minimum_quantity", "line_ids.tool_kit_line_id", "line_ids.state")
    def _compute_kit_completion(self):
        for assignment in self:
            kit = assignment.tool_kit_id
            if not kit:
                assignment.kit_completion_percent = 100.0
                assignment.kit_requirements_complete = True
                continue
            requirements = kit.line_ids.filtered("active")
            if not requirements:
                assignment.kit_completion_percent = 100.0
                assignment.kit_requirements_complete = True
                continue
            required_total = sum(requirements.mapped("minimum_quantity"))
            fulfilled = 0.0
            complete = True
            for req in requirements:
                # Missing/returned lines still prove the kit was issued on this
                # historical document. At Draft/Issue time only planned/issued
                # rows exist, so the same count safely drives readiness.
                count = len(assignment.line_ids.filtered(lambda line: line.tool_kit_line_id == req and line.state != "cancelled"))
                fulfilled += min(float(count), req.minimum_quantity)
                if req.is_mandatory and count < req.minimum_quantity:
                    complete = False
            assignment.kit_completion_percent = (fulfilled * 100.0 / required_total) if required_total else 100.0
            assignment.kit_requirements_complete = complete

    @api.constrains("planned_issue_datetime", "expected_return_datetime")
    def _check_dates(self):
        for assignment in self:
            if assignment.expected_return_datetime and assignment.expected_return_datetime <= assignment.planned_issue_datetime:
                raise ValidationError(_("Expected Return must be later than Planned Issue."))

    @api.constrains("company_id", "employee_id", "vehicle_id", "driver_id", "tool_kit_id", "operational_assignment_id", "trip_id", "workshop_order_id")
    def _check_company_scope(self):
        for assignment in self:
            if not assignment.employee_id and not assignment.vehicle_id:
                raise ValidationError(_("Tool Assignment requires an Employee and/or Unit."))
            for related, label in (
                (assignment.employee_id, _("Employee")),
                (assignment.vehicle_id, _("Unit")),
                (assignment.driver_id, _("Driver")),
                (assignment.tool_kit_id, _("Tool Kit")),
                (assignment.operational_assignment_id, _("Operational Assignment")),
                (assignment.trip_id, _("Trip")),
                (assignment.workshop_order_id, _("Workshop Order")),
            ):
                if related and "company_id" in related._fields and related.company_id and related.company_id != assignment.company_id:
                    raise ValidationError(_("%(label)s must belong to the Tool Assignment company.", label=label))
            if assignment.driver_id and assignment.driver_id.employee_id and assignment.employee_id and assignment.driver_id.employee_id != assignment.employee_id:
                raise ValidationError(_("When Driver and Employee are both selected, they must identify the same operational person."))
            if assignment.tool_kit_id:
                kit = assignment.tool_kit_id
                if kit.owner_type == "employee" and kit.employee_id != assignment.employee_id:
                    raise ValidationError(_("Employee-specific Tool Kit must be issued to its configured Employee."))
                if kit.owner_type == "vehicle" and kit.vehicle_id != assignment.vehicle_id:
                    raise ValidationError(_("Unit-specific Tool Kit must be issued to its configured Unit."))
            if assignment.trip_id:
                if assignment.vehicle_id and assignment.trip_id.vehicle_id != assignment.vehicle_id:
                    raise ValidationError(_("Trip Unit must match the Tool Assignment Unit."))
                if assignment.driver_id and assignment.trip_id.driver_id != assignment.driver_id:
                    raise ValidationError(_("Trip Driver must match the Tool Assignment Driver."))
            if assignment.workshop_order_id and assignment.vehicle_id and assignment.workshop_order_id.vehicle_id != assignment.vehicle_id:
                raise ValidationError(_("Workshop Order Unit must match the Tool Assignment Unit."))

    @api.onchange("driver_id")
    def _onchange_driver_id(self):
        for assignment in self:
            if assignment.driver_id:
                assignment.employee_id = assignment.driver_id.employee_id
                assignment.company_id = assignment.driver_id.company_id

    @api.onchange("vehicle_id")
    def _onchange_vehicle_id(self):
        for assignment in self:
            if assignment.vehicle_id:
                assignment.company_id = assignment.vehicle_id.company_id

    @api.onchange("trip_id")
    def _onchange_trip_id(self):
        for assignment in self:
            if assignment.trip_id:
                assignment.company_id = assignment.trip_id.company_id
                assignment.vehicle_id = assignment.trip_id.vehicle_id
                assignment.driver_id = assignment.trip_id.driver_id
                assignment.employee_id = assignment.trip_id.employee_id
                assignment.operational_assignment_id = assignment.trip_id.assignment_id

    @api.model_create_multi
    def create(self, vals_list):
        require_tool_user(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            if vals.get("state", "draft") != "draft":
                raise AccessError(_("Tool Assignments must be created in Draft."))
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("fleetone.tool.assignment") or "New"
            prepared.append(vals)
        records = super().create(prepared)
        records._check_company_scope()
        for assignment in records:
            assignment._create_event("created", _("Tool Assignment created."))
        return records

    def write(self, vals):
        vals = dict(vals)
        internal = is_internal_tool_assignment_operation(self.env)
        if not internal:
            require_tool_user(self.env)
            protected = {"state", "issue_datetime", "return_datetime", "issued_by_id", "returned_by_id", "handover_note", "cancel_reason"}
            if protected.intersection(vals):
                raise AccessError(_("Tool Assignment lifecycle/evidence fields can only be changed through workflow actions."))
            if any(assignment.state in ("returned", "cancelled") for assignment in self) and set(vals) - {"notes", "active"}:
                raise AccessError(_("Returned or Cancelled Tool Assignments are operationally locked."))
            if any(assignment.state == "issued" for assignment in self):
                if vals.get("active") is False:
                    raise AccessError(_("An Issued Tool Assignment cannot be archived. Return or resolve custody first."))
                locked = {"company_id", "employee_id", "vehicle_id", "driver_id", "tool_kit_id", "operational_assignment_id", "trip_id", "workshop_order_id", "planned_issue_datetime"}
                if locked.intersection(vals):
                    raise AccessError(_("Holder, provenance and kit fields are locked after issue."))
        result = super().write(vals)
        self._check_company_scope()
        if not internal and vals:
            for assignment in self:
                assignment._create_event("updated", _("Tool Assignment details updated: %s") % ", ".join(sorted(vals)))
        return result

    def unlink(self):
        require_tool_manager(self.env)
        for assignment in self:
            if assignment.state != "draft":
                raise UserError(_("Only Draft Tool Assignments may be deleted."))
            if assignment.event_ids.filtered(lambda event: event.event_type not in ("created", "updated", "tool_added", "kit_loaded")):
                raise UserError(_("Tool Assignments with lifecycle evidence cannot be deleted."))
        return super().unlink()

    def _internal_write(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def _create_event(self, event_type, message, *, line=None, tool=None, reason=None, old_state=None, new_state=None):
        self.ensure_one()
        return self.env["fleetone.tool.assignment.event"].sudo().with_context(**internal_context()).create({
            "assignment_id": self.id,
            "line_id": line.id if line else False,
            "company_id": self.company_id.id,
            "event_type": event_type,
            "event_datetime": fields.Datetime.now(),
            "user_id": self.env.user.id,
            "message": message,
            "reason": reason,
            "tool_inventory_id": tool.id if tool else False,
            "old_state": old_state,
            "new_state": new_state,
        })

    def _validate_issue_readiness(self):
        for assignment in self:
            assignment._check_company_scope()
            if assignment.state != "draft":
                raise UserError(_("Only Draft Tool Assignments can be issued."))
            if not assignment.line_ids:
                raise ValidationError(_("Add at least one serialized Tool before issue."))
            assignment.line_ids._validate_issue_readiness()
            if assignment.tool_kit_id:
                kit = assignment.tool_kit_id
                today = fields.Date.context_today(assignment)
                if kit.state != "active" or not kit.active:
                    raise ValidationError(_("The selected Tool Kit is not Active."))
                if kit.effective_date and kit.effective_date > today:
                    raise ValidationError(_("The selected Tool Kit is not yet effective."))
                if kit.expiration_date and kit.expiration_date < today:
                    raise ValidationError(_("The selected Tool Kit has expired."))
                if kit.mandatory_assignment and not assignment.kit_requirements_complete:
                    raise ValidationError(_("Complete all mandatory Tool Kit requirements before issue."))
                if not kit.allow_partial_assignment and assignment.kit_completion_percent < 100.0:
                    raise ValidationError(_("This Tool Kit does not allow partial assignment."))
        return True

    def action_load_tool_kit(self):
        require_tool_user(self.env)
        for assignment in self:
            if assignment.state != "draft":
                raise UserError(_("Tool Kit can be loaded only while the Tool Assignment is Draft."))
            kit = assignment.tool_kit_id
            if not kit:
                raise UserError(_("Select a Standard Tool Kit first."))
            existing_tools = assignment.line_ids.mapped("tool_inventory_id")
            created = 0
            for req in kit.line_ids.filtered("active"):
                tool = req.tool_inventory_id
                if not tool or tool in existing_tools:
                    continue
                self.env["fleetone.tool.assignment.line"].create({
                    "assignment_id": assignment.id,
                    "tool_inventory_id": tool.id,
                    "tool_kit_line_id": req.id,
                    "expected_return_datetime": assignment.expected_return_datetime,
                })
                existing_tools |= tool
                created += 1
            assignment._create_event("kit_loaded", _("Standard Tool Kit loaded; %s serialized Tool(s) prepared.") % created)
        return True

    def action_issue(self):
        require_tool_user(self.env)
        for assignment in self:
            assignment._validate_issue_readiness()
            issue_at = fields.Datetime.now()
            # Header first: #30's assignment-aware constraints can then resolve
            # each serialized line as a legitimate open custody relationship.
            assignment._internal_write({"state": "issued", "issue_datetime": issue_at, "issued_by_id": self.env.user.id})
            assignment.line_ids.filtered(lambda line: line.state == "planned")._issue_line(issue_at)
            assignment._create_event("issued", _("Tool Assignment issued to %s.") % assignment.holder_name, old_state="draft", new_state="issued")
        return True

    def _finalize_if_complete(self, return_at=None, handover_note=None):
        for assignment in self:
            if assignment.state != "issued":
                continue
            if assignment.line_ids.filtered(lambda line: line.state == "issued"):
                continue
            assignment._internal_write({
                "state": "returned",
                "return_datetime": return_at or fields.Datetime.now(),
                "returned_by_id": self.env.user.id,
                "handover_note": handover_note or assignment.handover_note,
            })
            assignment._create_event("returned", _("Tool Assignment fully returned / closed."), old_state="issued", new_state="returned")
        return True

    def action_open_return_wizard(self):
        self.ensure_one(); require_tool_user(self.env)
        if self.state != "issued":
            raise UserError(_("Only an Issued Tool Assignment can receive returns."))
        lines = self.line_ids.filtered(lambda line: line.state == "issued")
        return {
            "type": "ir.actions.act_window", "name": _("Return Tools"),
            "res_model": "fleetone.tool.return.wizard", "view_mode": "form", "target": "new",
            "context": {"default_assignment_id": self.id, "default_line_ids": [(6, 0, lines.ids)]},
        }

    def action_open_missing_wizard(self):
        self.ensure_one(); require_tool_manager(self.env)
        if self.state != "issued":
            raise UserError(_("Only an Issued Tool Assignment can report Missing Tools."))
        return {
            "type": "ir.actions.act_window", "name": _("Mark Tools Missing"),
            "res_model": "fleetone.tool.missing.wizard", "view_mode": "form", "target": "new",
            "context": {"default_assignment_id": self.id},
        }

    def action_cancel(self):
        require_tool_manager(self.env)
        for assignment in self:
            if assignment.state != "draft":
                raise UserError(_("Only Draft Tool Assignments can be cancelled. Issued custody must be returned or marked missing."))
            assignment.line_ids._internal_write({"state": "cancelled"})
            assignment._internal_write({"state": "cancelled", "cancel_reason": _("Cancelled by %s") % self.env.user.display_name})
            assignment._create_event("cancelled", _("Tool Assignment cancelled before issue."), old_state="draft", new_state="cancelled")
        return True

    def action_open_add_tools_wizard(self):
        self.ensure_one(); require_tool_user(self.env)
        if self.state != "draft":
            raise UserError(_("Tools can be added only while the Tool Assignment is Draft."))
        return {
            "type": "ir.actions.act_window", "name": _("Add Serialized Tools"),
            "res_model": "fleetone.tool.add.wizard", "view_mode": "form", "target": "new",
            "context": {"default_assignment_id": self.id},
        }

    def action_print_custody(self):
        self.ensure_one(); require_tool_viewer(self.env)
        return self.env.ref("fleetone_tool.action_report_tool_assignment_custody").report_action(self)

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

    def action_open_tool_kit(self):
        self.ensure_one(); require_tool_viewer(self.env)
        if not self.tool_kit_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Tool Kit"), "res_model": "fleetone.tool.kit", "res_id": self.tool_kit_id.id, "view_mode": "form"}

    def action_open_events(self):
        self.ensure_one(); require_tool_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Custody Evidence"), "res_model": "fleetone.tool.assignment.event", "view_mode": "list,form", "domain": [("assignment_id", "=", self.id)]}

    def action_open_inventory(self):
        self.ensure_one(); require_tool_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Serialized Tools"), "res_model": "fleetone.tool.inventory", "view_mode": "list,form,kanban", "domain": [("id", "in", self.tool_inventory_ids.ids)]}

    def action_open_operational_assignment(self):
        self.ensure_one(); require_tool_viewer(self.env)
        if not self.operational_assignment_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Operational Assignment"), "res_model": "fleetone.assignment", "res_id": self.operational_assignment_id.id, "view_mode": "form"}

    def action_open_trip(self):
        self.ensure_one(); require_tool_viewer(self.env)
        if not self.trip_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Trip"), "res_model": "fleetone.trip", "res_id": self.trip_id.id, "view_mode": "form"}

    def action_open_workshop_order(self):
        self.ensure_one(); require_tool_viewer(self.env)
        if not self.workshop_order_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Workshop Order"), "res_model": "fleetone.workshop.order", "res_id": self.workshop_order_id.id, "view_mode": "form"}

    @api.model
    def _cron_review_overdue_tool_assignments(self):
        overdue = self.search([("state", "=", "issued"), ("is_overdue", "=", True)])
        activity_type = self.env.ref("fleetone_tool.mail_activity_type_tool_assignment_review", raise_if_not_found=False)
        if not activity_type:
            return True
        Activity = self.env["mail.activity"]
        model_id = self.env["ir.model"]._get_id(self._name)
        for assignment in overdue:
            if Activity.search_count([
                ("res_model_id", "=", model_id), ("res_id", "=", assignment.id),
                ("activity_type_id", "=", activity_type.id), ("user_id", "=", assignment.responsible_user_id.id),
            ]):
                continue
            assignment.activity_schedule(
                activity_type_id=activity_type.id,
                user_id=assignment.responsible_user_id.id,
                summary=_("Tool custody overdue review"),
                note=_("One or more serialized Tools are past the expected return date."),
            )
        return True
