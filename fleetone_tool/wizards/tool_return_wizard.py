# -*- coding: utf-8 -*-
from odoo import fields, models, _
from odoo.exceptions import ValidationError

from ..models.common import require_tool_user


class FleetOneToolReturnWizard(models.TransientModel):
    _name = "fleetone.tool.return.wizard"
    _description = "Return Serialized Tools"

    assignment_id = fields.Many2one("fleetone.tool.assignment", required=True, readonly=True)
    line_ids = fields.Many2many(
        "fleetone.tool.assignment.line", "fo_tool_ret_line_rel", "wizard_id", "line_id",
        string="Tools to Return", required=True,
        domain="[('assignment_id', '=', assignment_id), ('state', '=', 'issued')]",
    )
    return_datetime = fields.Datetime(required=True, default=fields.Datetime.now)
    return_condition = fields.Selection(
        [("good", "Good"), ("fair", "Fair"), ("damaged", "Damaged"), ("unserviceable", "Unserviceable")],
        required=True, default="good",
    )
    note = fields.Text()

    def action_confirm(self):
        self.ensure_one(); require_tool_user(self.env)
        if self.assignment_id.state != "issued":
            raise ValidationError(_("Only an Issued Tool Assignment can receive returns."))
        if any(line.assignment_id != self.assignment_id or line.state != "issued" for line in self.line_ids):
            raise ValidationError(_("Select only currently Issued lines from this Tool Assignment."))
        self.line_ids._return_line(self.return_datetime, self.return_condition, self.note)
        self.assignment_id._finalize_if_complete(self.return_datetime, self.note)
        return {"type": "ir.actions.act_window_close"}
