# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import ValidationError

from ..models.common import require_tool_manager


class FleetOneToolMissingWizard(models.TransientModel):
    _name = "fleetone.tool.missing.wizard"
    _description = "Mark Serialized Tools Missing"

    assignment_id = fields.Many2one("fleetone.tool.assignment", required=True, readonly=True)
    line_ids = fields.Many2many(
        "fleetone.tool.assignment.line", "fo_tool_miss_line_rel", "wizard_id", "line_id",
        string="Missing Tools", required=True,
        domain="[('assignment_id', '=', assignment_id), ('state', '=', 'issued')]",
    )
    missing_datetime = fields.Datetime(required=True, default=fields.Datetime.now)
    reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one(); require_tool_manager(self.env)
        if self.assignment_id.state != "issued":
            raise ValidationError(_("Only an Issued Tool Assignment can report Missing Tools."))
        if any(line.assignment_id != self.assignment_id or line.state != "issued" for line in self.line_ids):
            raise ValidationError(_("Select only currently Issued lines from this Tool Assignment."))
        self.line_ids._mark_missing(self.missing_datetime, self.reason)
        self.assignment_id._finalize_if_complete(self.missing_datetime, self.reason)
        return {"type": "ir.actions.act_window_close"}
