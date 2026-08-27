# -*- coding: utf-8 -*-
"""Fast but governed creation of a Tool Assignment."""
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

from ..models.common import require_tool_user


class FleetOneToolQuickIssueWizard(models.TransientModel):
    _name = "fleetone.tool.quick.issue.wizard"
    _description = "FleetOne Tool Quick Issue"

    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company)
    employee_id = fields.Many2one("hr.employee", domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]")
    vehicle_id = fields.Many2one("fleet.vehicle", domain="[('company_id', '=', company_id)]")
    driver_id = fields.Many2one("fleetone.driver", domain="[('company_id', '=', company_id), ('active', '=', True)]")
    tool_kit_id = fields.Many2one("fleetone.tool.kit", domain="[('company_id', '=', company_id), ('state', '=', 'active'), ('active', '=', True)]")
    tool_ids = fields.Many2many(
        "fleetone.tool.inventory", "fo_tool_qi_tool_rel", "wizard_id", "tool_id",
        string="Serialized Tools",
        domain="[('company_id', '=', company_id), ('active', '=', True), ('state', '=', 'available')]",
    )
    expected_return_datetime = fields.Datetime()
    note = fields.Text()
    issue_now = fields.Boolean(default=True)

    @api.onchange("driver_id")
    def _onchange_driver_id(self):
        if self.driver_id:
            self.employee_id = self.driver_id.employee_id
            self.company_id = self.driver_id.company_id

    @api.onchange("vehicle_id")
    def _onchange_vehicle_id(self):
        if self.vehicle_id:
            self.company_id = self.vehicle_id.company_id

    def action_confirm(self):
        self.ensure_one(); require_tool_user(self.env)
        if not self.employee_id and not self.vehicle_id:
            raise ValidationError(_("Select an Employee and/or Unit."))
        if not self.tool_ids and not self.tool_kit_id:
            raise ValidationError(_("Select at least one serialized Tool or a Standard Tool Kit."))
        not_ready = self.tool_ids.filtered(lambda tool: tool.state != "available" or not tool.can_be_assigned)
        if not_ready:
            raise ValidationError(_("These Tools are not assignment-ready: %s") % ", ".join(not_ready.mapped("display_name")))

        assignment = self.env["fleetone.tool.assignment"].create({
            "company_id": self.company_id.id,
            "employee_id": self.employee_id.id if self.employee_id else False,
            "vehicle_id": self.vehicle_id.id if self.vehicle_id else False,
            "driver_id": self.driver_id.id if self.driver_id else False,
            "tool_kit_id": self.tool_kit_id.id if self.tool_kit_id else False,
            "expected_return_datetime": self.expected_return_datetime,
            "notes": self.note,
        })
        for tool in self.tool_ids:
            self.env["fleetone.tool.assignment.line"].create({
                "assignment_id": assignment.id,
                "tool_inventory_id": tool.id,
                "expected_return_datetime": self.expected_return_datetime,
            })
        if self.tool_kit_id and self.tool_kit_id.auto_prepare_assignment:
            assignment.action_load_tool_kit()
        if self.issue_now:
            assignment.action_issue()
        return {
            "type": "ir.actions.act_window", "name": _("Tool Assignment"),
            "res_model": "fleetone.tool.assignment", "res_id": assignment.id,
            "view_mode": "form", "target": "current",
        }
