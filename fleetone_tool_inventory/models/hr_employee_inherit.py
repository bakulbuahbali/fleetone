# -*- coding: utf-8 -*-
"""Tracker #11 employee Tool handoff, completed owner-safely by addon #30."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError


class HrEmployee(models.Model):
    _inherit = "hr.employee"

    tracker_enabled = fields.Boolean(string="Tracker / Tool Tracking Enabled", default=True, tracking=True)
    tracker_employee_code = fields.Char(compute="_compute_tracker_employee_code", store=True)
    tracker_contact_phone = fields.Char(compute="_compute_tracker_contact_details", store=True)
    tracker_contact_email = fields.Char(compute="_compute_tracker_contact_details", store=True)
    tool_assignment_count = fields.Integer(compute="_compute_tool_tracker_counts")
    active_tool_assignment_count = fields.Integer(compute="_compute_tool_tracker_counts")
    tool_kit_count = fields.Integer(compute="_compute_tool_tracker_counts")
    tool_inventory_count = fields.Integer(compute="_compute_tool_tracker_counts")
    last_tool_assignment_date = fields.Datetime(compute="_compute_tool_tracker_last_activity")
    tool_tracker_status = fields.Selection(
        [("disabled", "Disabled"), ("not_linked", "Not Linked"), ("idle", "Idle"), ("active", "Active")],
        compute="_compute_tool_tracker_status", search="_search_tool_tracker_status",
    )
    has_driving_license_attachment = fields.Boolean(compute="_compute_has_driving_license_attachment")
    prepared_for_tool_assignment = fields.Boolean(default=True)
    prepared_for_tool_kit = fields.Boolean(default=True)
    prepared_for_driver_bridge = fields.Boolean(default=True)

    @api.depends("barcode", "work_email", "name")
    def _compute_tracker_employee_code(self):
        for employee in self:
            employee.tracker_employee_code = employee.barcode or (f"EMP-{employee.id}" if employee.id else False)

    @api.depends("work_phone", "mobile_phone", "work_email")
    def _compute_tracker_contact_details(self):
        for employee in self:
            employee.tracker_contact_phone = employee.mobile_phone or employee.work_phone
            employee.tracker_contact_email = employee.work_email

    @api.model
    def _tool_assignment_model_exists(self):
        return "fleetone.tool.assignment" in self.env

    @api.model
    def _tool_kit_model_exists(self):
        return "fleetone.tool.kit" in self.env

    @api.model
    def _tool_inventory_model_exists(self):
        return "fleetone.tool.inventory" in self.env

    @api.model
    def _get_tool_assignment_model(self):
        return self.env["fleetone.tool.assignment"] if self._tool_assignment_model_exists() else False

    @api.model
    def _get_tool_kit_model(self):
        return self.env["fleetone.tool.kit"] if self._tool_kit_model_exists() else False

    @api.model
    def _get_tool_inventory_model(self):
        return self.env["fleetone.tool.inventory"] if self._tool_inventory_model_exists() else False

    @api.model
    def _tool_assignment_supports_employee(self):
        model = self._get_tool_assignment_model()
        return bool(model and any(name in model._fields for name in ("employee_id", "holder_employee_id")))

    @api.model
    def _tool_assignment_supports_state(self):
        model = self._get_tool_assignment_model(); return bool(model and "state" in model._fields)

    @api.model
    def _tool_assignment_supports_active(self):
        model = self._get_tool_assignment_model(); return bool(model and "active" in model._fields)

    @api.model
    def _tool_assignment_supports_assignment_datetime(self):
        model = self._get_tool_assignment_model(); return bool(model and any(name in model._fields for name in ("assignment_datetime", "start_datetime", "issue_datetime", "date_start")))

    @api.model
    def _tool_inventory_supports_employee(self):
        model = self._get_tool_inventory_model(); return bool(model and "current_employee_id" in model._fields)

    @api.model
    def _tool_inventory_supports_holder_employee(self):
        model = self._get_tool_inventory_model(); return bool(model and "holder_employee_id" in model._fields)

    @api.model
    def _tool_kit_supports_employee(self):
        model = self._get_tool_kit_model(); return bool(model and any(name in model._fields for name in ("employee_id", "default_employee_id")))

    def _assignment_domain_for_employee(self):
        self.ensure_one()
        model = self._get_tool_assignment_model()
        if not model:
            return []
        for name in ("employee_id", "holder_employee_id"):
            if name in model._fields:
                return [(name, "=", self.id)]
        return [("id", "=", 0)]

    def _compute_tool_tracker_counts(self):
        Tool = self._get_tool_inventory_model()
        Assignment = self._get_tool_assignment_model()
        Kit = self._get_tool_kit_model()
        for employee in self:
            employee.tool_inventory_count = Tool.search_count([("current_employee_id", "=", employee.id)]) if Tool else 0
            domain = employee._assignment_domain_for_employee() if Assignment else []
            employee.tool_assignment_count = Assignment.search_count(domain) if Assignment and domain else 0
            active_count = 0
            if Assignment and domain:
                if "state" in Assignment._fields:
                    active_count = Assignment.search_count(domain + [("state", "in", ("active", "assigned", "open", "issued"))])
                elif "active" in Assignment._fields:
                    active_count = Assignment.search_count(domain + [("active", "=", True)])
            employee.active_tool_assignment_count = active_count
            kit_domain = [("employee_id", "=", employee.id)] if Kit and "employee_id" in Kit._fields else [("id", "=", 0)]
            employee.tool_kit_count = Kit.search_count(kit_domain) if Kit else 0

    def _compute_tool_tracker_last_activity(self):
        Assignment = self._get_tool_assignment_model()
        for employee in self:
            employee.last_tool_assignment_date = False
            if not Assignment:
                continue
            domain = employee._assignment_domain_for_employee()
            if not domain:
                continue
            date_field = next((name for name in ("assignment_datetime", "start_datetime", "issue_datetime", "date_start", "create_date") if name in Assignment._fields), None)
            if date_field:
                rec = Assignment.search(domain, order=f"{date_field} desc, id desc", limit=1)
                employee.last_tool_assignment_date = rec[date_field] if rec else False

    @api.depends("tracker_enabled", "active_tool_assignment_count", "tool_inventory_count")
    def _compute_tool_tracker_status(self):
        for employee in self:
            if not employee.tracker_enabled:
                employee.tool_tracker_status = "disabled"
            elif not employee.tool_inventory_count and not employee.tool_assignment_count:
                employee.tool_tracker_status = "not_linked"
            elif employee.active_tool_assignment_count:
                employee.tool_tracker_status = "active"
            else:
                employee.tool_tracker_status = "idle"

    @api.model
    def _search_tool_tracker_status(self, operator, value):
        # Correctness first: compute the small HR set and translate it to IDs.
        employees = self.search([]).filtered(lambda e: e.tool_tracker_status == value)
        return [("id", "in" if operator in ("=", "in") else "not in", employees.ids)]

    def _compute_has_driving_license_attachment(self):
        Attachment = self.env["ir.attachment"]
        for employee in self:
            employee.has_driving_license_attachment = bool(Attachment.search_count([
                ("res_model", "=", "hr.employee"), ("res_id", "=", employee.id),
                "|", ("name", "ilike", "license"), ("name", "ilike", "sim"),
            ]))

    def _prepare_employee_assignment_defaults(self):
        self.ensure_one()
        return {"default_employee_id": self.id, "default_company_id": self.company_id.id if self.company_id else False}

    def _prepare_employee_tool_tracker_payload(self):
        self.ensure_one()
        return {
            "employee_id": self.id,
            "employee_code": self.tracker_employee_code,
            "company_id": self.company_id.id if self.company_id else False,
            "tracker_enabled": self.tracker_enabled,
            "tool_inventory_count": self.tool_inventory_count,
            "tool_assignment_count": self.tool_assignment_count,
            "active_tool_assignment_count": self.active_tool_assignment_count,
            "tool_tracker_status": self.tool_tracker_status,
        }

    def action_enable_tracker_tool(self):
        self.write({"tracker_enabled": True}); return True

    def action_disable_tracker_tool(self):
        if any(employee.active_tool_assignment_count for employee in self):
            raise AccessError(_("Close active Tool Assignments before disabling Tool Tracking."))
        self.write({"tracker_enabled": False}); return True

    def _missing_tool_owner_notification(self):
        return {"type": "ir.actions.client", "tag": "display_notification", "params": {"title": _("Tool Assignment"), "message": _("Tool Kit / Tool Assignment is owned by addon #31 fleetone_tool and is not installed yet."), "type": "info", "sticky": False}}

    def action_open_tool_inventory(self):
        self.ensure_one()
        return {"type": "ir.actions.act_window", "name": _("Tool Inventory"), "res_model": "fleetone.tool.inventory", "view_mode": "list,form,kanban", "domain": [("current_employee_id", "=", self.id)]}

    def action_open_tool_assignments(self):
        self.ensure_one()
        if not self._tool_assignment_model_exists(): return self._missing_tool_owner_notification()
        return {"type": "ir.actions.act_window", "name": _("Tool Assignments"), "res_model": "fleetone.tool.assignment", "view_mode": "list,form", "domain": self._assignment_domain_for_employee(), "context": self._prepare_employee_assignment_defaults()}

    def action_open_tool_assignment_wizard(self):
        self.ensure_one()
        if not self._tool_assignment_model_exists(): return self._missing_tool_owner_notification()
        return self.action_open_tool_assignments()

    def action_open_tool_kits(self):
        self.ensure_one()
        if not self._tool_kit_model_exists(): return self._missing_tool_owner_notification()
        Kit = self.env["fleetone.tool.kit"]
        domain = [("employee_id", "=", self.id)] if "employee_id" in Kit._fields else []
        return {"type": "ir.actions.act_window", "name": _("Tool Kits"), "res_model": "fleetone.tool.kit", "view_mode": "list,form", "domain": domain}

    @api.model_create_multi
    def create(self, vals_list):
        return super().create(vals_list)

    def write(self, vals):
        return super().write(vals)
