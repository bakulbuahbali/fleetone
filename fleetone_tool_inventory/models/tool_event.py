# -*- coding: utf-8 -*-
"""Immutable Tool Inventory audit evidence."""
from odoo import api, fields, models, _
from odoo.exceptions import AccessError
from .common import is_internal_tool_operation, require_tool_viewer


class FleetOneToolEvent(models.Model):
    _name = "fleetone.tool.event"
    _description = "FleetOne Tool Event"
    _order = "event_datetime desc, id desc"

    tool_id = fields.Many2one("fleetone.tool.inventory", required=True, ondelete="cascade", index=True, readonly=True)
    company_id = fields.Many2one("res.company", required=True, index=True, readonly=True)
    event_type = fields.Selection([
        ("created", "Created"), ("updated", "Updated"), ("state", "Lifecycle"),
        ("movement", "Storage Movement"), ("inspection", "Inspection"),
        ("calibration", "Calibration"), ("count", "Physical Count"),
        ("assignment", "Tool Assignment Bridge"), ("other", "Other"),
    ], required=True, index=True, readonly=True)
    event_datetime = fields.Datetime(required=True, default=fields.Datetime.now, index=True, readonly=True)
    user_id = fields.Many2one("res.users", required=True, default=lambda self:self.env.user, readonly=True, ondelete="restrict")
    summary = fields.Char(required=True, readonly=True)
    details = fields.Text(readonly=True)
    source_model = fields.Char(readonly=True)
    source_record_id = fields.Integer(readonly=True)
    old_state = fields.Char(readonly=True)
    new_state = fields.Char(readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal_tool_operation(self.env):
            raise AccessError(_("Tool Events are created only by controlled Tool Inventory workflows."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Tool Event evidence is immutable."))

    def unlink(self):
        raise AccessError(_("Tool Event evidence is immutable."))

    def action_open_tool(self):
        self.ensure_one(); require_tool_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Tool Inventory"),"res_model":"fleetone.tool.inventory","res_id":self.tool_id.id,"view_mode":"form","target":"current"}

    def action_open_event(self):
        self.ensure_one(); require_tool_viewer(self.env)
        return {"type":"ir.actions.act_window","name":_("Tool Audit Event"),"res_model":self._name,"res_id":self.id,"view_mode":"form","target":"current"}
