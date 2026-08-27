# -*- coding: utf-8 -*-
"""Immutable Tool Assignment evidence ledger."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import is_internal_tool_assignment_operation, require_tool_viewer


class FleetOneToolAssignmentEvent(models.Model):
    _name = "fleetone.tool.assignment.event"
    _description = "FleetOne Tool Assignment Event"
    _order = "event_datetime desc, id desc"
    _rec_name = "message"

    assignment_id = fields.Many2one("fleetone.tool.assignment", required=True, ondelete="cascade", index=True, readonly=True)
    line_id = fields.Many2one("fleetone.tool.assignment.line", ondelete="set null", index=True, readonly=True)
    company_id = fields.Many2one("res.company", required=True, index=True, readonly=True)
    event_type = fields.Selection(
        [
            ("created", "Created"), ("updated", "Updated"), ("kit_loaded", "Kit Loaded"),
            ("tool_added", "Tool Added"), ("issued", "Issued"), ("tool_returned", "Tool Returned"),
            ("tool_missing", "Tool Missing"), ("returned", "Fully Returned"),
            ("cancelled", "Cancelled"), ("review", "Review"),
        ],
        required=True, index=True, readonly=True,
    )
    event_datetime = fields.Datetime(required=True, default=fields.Datetime.now, index=True, readonly=True)
    user_id = fields.Many2one("res.users", required=True, default=lambda self: self.env.user, ondelete="restrict", readonly=True)
    message = fields.Text(required=True, readonly=True)
    reason = fields.Text(readonly=True)
    tool_inventory_id = fields.Many2one("fleetone.tool.inventory", ondelete="set null", readonly=True, index=True)
    old_state = fields.Char(readonly=True)
    new_state = fields.Char(readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_tool_assignment_operation(self.env):
            raise AccessError(_("Tool Assignment Events are created only by controlled workflows."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Tool Assignment Events are immutable."))

    def unlink(self):
        raise AccessError(_("Tool Assignment Events are immutable."))

    def action_open_assignment(self):
        self.ensure_one(); require_tool_viewer(self.env)
        return {"type": "ir.actions.act_window", "name": _("Tool Assignment"), "res_model": "fleetone.tool.assignment", "res_id": self.assignment_id.id, "view_mode": "form"}

    def action_open_tool(self):
        self.ensure_one(); require_tool_viewer(self.env)
        if not self.tool_inventory_id:
            return False
        return {"type": "ir.actions.act_window", "name": _("Tool Inventory"), "res_model": "fleetone.tool.inventory", "res_id": self.tool_inventory_id.id, "view_mode": "form"}
