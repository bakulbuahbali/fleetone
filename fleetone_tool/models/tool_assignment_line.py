# -*- coding: utf-8 -*-
"""Serialized custody lines for FleetOne Tool Assignment."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError, UserError, ValidationError

from .common import (
    internal_context,
    is_internal_tool_assignment_operation,
    require_tool_manager,
    require_tool_user,
    require_tool_viewer,
)


class FleetOneToolAssignmentLine(models.Model):
    _name = "fleetone.tool.assignment.line"
    _description = "FleetOne Tool Assignment Line"
    _order = "sequence, id"

    assignment_id = fields.Many2one("fleetone.tool.assignment", required=True, ondelete="cascade", index=True)
    company_id = fields.Many2one(related="assignment_id.company_id", store=True, readonly=True, index=True)
    sequence = fields.Integer(default=10)
    tool_inventory_id = fields.Many2one(
        "fleetone.tool.inventory", string="Serialized Tool", required=True, ondelete="restrict", index=True,
        domain="[('company_id', '=', company_id), ('active', '=', True)]",
    )
    tool_kit_line_id = fields.Many2one(
        "fleetone.tool.kit.line", string="Kit Requirement", ondelete="set null",
        domain="[('company_id', '=', company_id)]",
    )
    tool_code_snapshot = fields.Char(readonly=True, copy=False)
    tool_name_snapshot = fields.Char(readonly=True, copy=False)
    serial_number_snapshot = fields.Char(readonly=True, copy=False)
    asset_tag_snapshot = fields.Char(readonly=True, copy=False)
    state = fields.Selection(
        [("planned", "Planned"), ("issued", "Issued"), ("returned", "Returned"), ("missing", "Missing"), ("cancelled", "Cancelled")],
        default="planned", required=True, readonly=True, copy=False, index=True,
    )
    issue_datetime = fields.Datetime(readonly=True, copy=False, index=True)
    expected_return_datetime = fields.Datetime(index=True)
    return_datetime = fields.Datetime(readonly=True, copy=False, index=True)
    issue_condition = fields.Selection(
        [("new", "New"), ("good", "Good"), ("fair", "Fair"), ("damaged", "Damaged"), ("unserviceable", "Unserviceable")],
        readonly=True, copy=False,
    )
    return_condition = fields.Selection(
        [("good", "Good"), ("fair", "Fair"), ("damaged", "Damaged"), ("unserviceable", "Unserviceable"), ("lost", "Lost")],
        readonly=True, copy=False,
    )
    issued_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    returned_by_id = fields.Many2one("res.users", readonly=True, copy=False)
    issue_note = fields.Text()
    return_note = fields.Text(readonly=True, copy=False)
    missing_reason = fields.Text(readonly=True, copy=False)
    is_overdue = fields.Boolean(compute="_compute_is_overdue", search="_search_is_overdue")
    custody_hours = fields.Float(compute="_compute_custody_hours")

    _uniq_assignment_tool = models.Constraint(
        "UNIQUE(assignment_id, tool_inventory_id)",
        "A serialized Tool can appear only once on the same Tool Assignment.",
    )

    @api.depends("state", "expected_return_datetime")
    def _compute_is_overdue(self):
        now = fields.Datetime.now()
        for line in self:
            line.is_overdue = bool(line.state == "issued" and line.expected_return_datetime and line.expected_return_datetime < now)

    @api.model
    def _search_is_overdue(self, operator, value):
        if operator not in ("=", "!="):
            raise NotImplementedError(_("Overdue supports only '=' and '!=' searches."))
        want = bool(value)
        if operator == "!=":
            want = not want
        now = fields.Datetime.now()
        overdue_domain = [("state", "=", "issued"), ("expected_return_datetime", "!=", False), ("expected_return_datetime", "<", now)]
        if want:
            return overdue_domain
        return ["|", ("state", "!=", "issued"), "|", ("expected_return_datetime", "=", False), ("expected_return_datetime", ">=", now)]

    @api.depends("issue_datetime", "return_datetime", "state")
    def _compute_custody_hours(self):
        now = fields.Datetime.now()
        for line in self:
            if not line.issue_datetime:
                line.custody_hours = 0.0
                continue
            end = line.return_datetime or (now if line.state == "issued" else line.issue_datetime)
            line.custody_hours = max((end - line.issue_datetime).total_seconds() / 3600.0, 0.0)

    @api.constrains("company_id", "tool_inventory_id", "tool_kit_line_id")
    def _check_company_scope(self):
        for line in self:
            if line.tool_inventory_id.company_id != line.company_id:
                raise ValidationError(_("Tool Inventory and Tool Assignment must belong to the same company."))
            if line.tool_kit_line_id and line.tool_kit_line_id.company_id != line.company_id:
                raise ValidationError(_("Kit Requirement and Tool Assignment must belong to the same company."))

    @api.onchange("tool_inventory_id")
    def _onchange_tool_inventory_id(self):
        for line in self:
            if line.tool_inventory_id and not line.expected_return_datetime:
                line.expected_return_datetime = line.assignment_id.expected_return_datetime

    @api.model_create_multi
    def create(self, vals_list):
        require_tool_user(self.env)
        prepared = []
        for incoming in vals_list:
            vals = dict(incoming)
            assignment = self.env["fleetone.tool.assignment"].browse(vals.get("assignment_id"))
            if not assignment:
                raise ValidationError(_("Tool Assignment is required."))
            if assignment.state != "draft":
                raise UserError(_("Serialized Tools can be added only while the Tool Assignment is Draft."))
            tool = self.env["fleetone.tool.inventory"].browse(vals.get("tool_inventory_id"))
            if not tool:
                raise ValidationError(_("Serialized Tool is required."))
            vals.setdefault("expected_return_datetime", assignment.expected_return_datetime)
            vals.setdefault("tool_code_snapshot", tool.code)
            vals.setdefault("tool_name_snapshot", tool.name)
            vals.setdefault("serial_number_snapshot", tool.serial_number)
            vals.setdefault("asset_tag_snapshot", tool.asset_tag)
            prepared.append(vals)
        records = super().create(prepared)
        records._check_company_scope()
        for line in records:
            line.assignment_id._create_event("tool_added", _("Serialized Tool added to custody document."), line=line, tool=line.tool_inventory_id)
        return records

    def write(self, vals):
        vals = dict(vals)
        internal = is_internal_tool_assignment_operation(self.env)
        if not internal:
            require_tool_user(self.env)
            protected = {
                "state", "issue_datetime", "return_datetime", "issue_condition", "return_condition",
                "issued_by_id", "returned_by_id", "return_note", "missing_reason",
                "tool_code_snapshot", "tool_name_snapshot", "serial_number_snapshot", "asset_tag_snapshot",
            }
            if protected.intersection(vals):
                raise AccessError(_("Custody lifecycle/evidence fields can only be changed through Tool Assignment actions."))
            if any(line.assignment_id.state != "draft" for line in self):
                raise AccessError(_("Issued or terminal Tool Assignment lines are locked."))
        result = super().write(vals)
        self._check_company_scope()
        return result

    def unlink(self):
        require_tool_user(self.env)
        if any(line.assignment_id.state != "draft" or line.state != "planned" for line in self):
            raise UserError(_("Only Planned lines on a Draft Tool Assignment can be removed."))
        return super().unlink()

    def _internal_write(self, vals):
        return self.with_context(**internal_context()).write(vals)

    def _validate_issue_readiness(self):
        for line in self:
            tool = line.tool_inventory_id
            if not tool.active:
                raise ValidationError(_("Tool %s is archived.") % tool.display_name)
            if tool.state != "available":
                raise ValidationError(_("Tool %s must be Available before issue.") % tool.display_name)
            if not tool.can_be_assigned:
                raise ValidationError(_("Tool %s is not assignment-ready. Review condition, calibration and maintenance due dates.") % tool.display_name)
            conflicts = self.search([
                ("id", "!=", line.id), ("tool_inventory_id", "=", tool.id), ("state", "=", "issued"),
            ], limit=1)
            if conflicts:
                raise ValidationError(_("Tool %s already has an active custody line.") % tool.display_name)
        return True

    def _issue_line(self, issue_at):
        for line in self:
            if line.state != "planned":
                continue
            line._validate_issue_readiness()
            line._internal_write({
                "state": "issued",
                "issue_datetime": issue_at,
                "issue_condition": line.tool_inventory_id.condition_state,
                "issued_by_id": self.env.user.id,
            })
            # #30 remains lifecycle owner. With the header already in Issued,
            # its hook can safely switch the serialized asset to Assigned.
            line.tool_inventory_id._after_assignment_opened(line.assignment_id)
            line.assignment_id._create_event(
                "issued", _("Serialized Tool issued."), line=line, tool=line.tool_inventory_id,
                old_state="planned", new_state="issued",
            )
        return True

    def _return_line(self, return_at, condition, note=None):
        for line in self:
            if line.state != "issued":
                raise UserError(_("Only Issued custody lines can be returned."))
            if condition not in ("good", "fair", "damaged", "unserviceable"):
                raise ValidationError(_("Select a valid return condition."))
            line._internal_write({
                "state": "returned", "return_datetime": return_at,
                "return_condition": condition, "return_note": note or False,
                "returned_by_id": self.env.user.id,
            })
            tool = line.tool_inventory_id
            # The #31 override of #30 _get_open_assignments is line-aware, so a
            # partially returned tool is no longer treated as actively assigned.
            tool._after_assignment_closed(line.assignment_id)
            if condition in ("damaged", "unserviceable"):
                tool.action_set_maintenance()
            tool.write({"condition_state": condition})
            line.assignment_id._create_event(
                "tool_returned", _("Serialized Tool returned."), line=line, tool=tool,
                old_state="issued", new_state="returned",
            )
        return True

    def _mark_missing(self, missing_at, reason):
        require_tool_manager(self.env)
        if not reason or not reason.strip():
            raise ValidationError(_("A Missing Tool reason is required."))
        for line in self:
            if line.state != "issued":
                raise UserError(_("Only Issued custody lines can be marked Missing."))
            line._internal_write({
                "state": "missing", "return_datetime": missing_at,
                "return_condition": "lost", "missing_reason": reason.strip(),
                "returned_by_id": self.env.user.id,
            })
            tool = line.tool_inventory_id
            tool._after_assignment_closed(line.assignment_id)
            tool.action_mark_lost()
            line.assignment_id._create_event(
                "tool_missing", _("Serialized Tool reported Missing and moved to Lost lifecycle."),
                line=line, tool=tool, reason=reason.strip(), old_state="issued", new_state="missing",
            )
        return True

    def action_open_tool(self):
        self.ensure_one(); require_tool_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Tool Inventory"), "res_model": "fleetone.tool.inventory", "res_id": self.tool_inventory_id.id, "view_mode": "form"}

    def action_return_tool(self):
        self.ensure_one(); require_tool_user(self.env)
        if self.state != "issued":
            raise UserError(_("Only an Issued Tool can be returned."))
        return {
            "type": "ir.actions.act_window", "name": _("Return Tool"),
            "res_model": "fleetone.tool.return.wizard", "view_mode": "form", "target": "new",
            "context": {"default_assignment_id": self.assignment_id.id, "default_line_ids": [(6, 0, [self.id])]},
        }

    def action_mark_missing(self):
        self.ensure_one(); require_tool_manager(self.env)
        if self.state != "issued":
            raise UserError(_("Only an Issued Tool can be marked Missing."))
        return {
            "type": "ir.actions.act_window", "name": _("Mark Tool Missing"),
            "res_model": "fleetone.tool.missing.wizard", "view_mode": "form", "target": "new",
            "context": {"default_assignment_id": self.assignment_id.id, "default_line_ids": [(6, 0, [self.id])]},
        }
