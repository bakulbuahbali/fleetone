# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import ValidationError

from ..models.common import require_tool_user


class FleetOneToolAddWizard(models.TransientModel):
    _name = "fleetone.tool.add.wizard"
    _description = "Add Serialized Tools to Tool Assignment"

    assignment_id = fields.Many2one("fleetone.tool.assignment", required=True, readonly=True)
    company_id = fields.Many2one(related="assignment_id.company_id", readonly=True)
    tool_kit_line_id = fields.Many2one(
        "fleetone.tool.kit.line", string="Kit Requirement",
        domain="[('tool_kit_id', '=', assignment_id.tool_kit_id), ('active', '=', True)]",
    )
    tool_ids = fields.Many2many(
        "fleetone.tool.inventory", "fo_tool_add_rel", "wizard_id", "tool_id",
        required=True, string="Available Serialized Tools",
        domain="[('company_id', '=', company_id), ('active', '=', True), ('state', '=', 'available')]",
    )
    expected_return_datetime = fields.Datetime()

    def action_confirm(self):
        self.ensure_one(); require_tool_user(self.env)
        if self.assignment_id.state != "draft":
            raise ValidationError(_("Tools can be added only while the Tool Assignment is Draft."))
        not_ready = self.tool_ids.filtered(lambda tool: tool.state != "available" or not tool.can_be_assigned)
        if not_ready:
            raise ValidationError(_("These Tools are not assignment-ready: %s") % ", ".join(not_ready.mapped("display_name")))
        existing = self.assignment_id.line_ids.mapped("tool_inventory_id")
        for tool in self.tool_ids - existing:
            self.env["fleetone.tool.assignment.line"].create({
                "assignment_id": self.assignment_id.id,
                "tool_inventory_id": tool.id,
                "tool_kit_line_id": self.tool_kit_line_id.id if self.tool_kit_line_id else False,
                "expected_return_datetime": self.expected_return_datetime or self.assignment_id.expected_return_datetime,
            })
        return {"type": "ir.actions.act_window_close"}
