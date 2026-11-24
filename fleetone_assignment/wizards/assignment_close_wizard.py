
# -*- coding: utf-8 -*-
"""Close / cancel Assignment with explicit handover reason."""

from odoo import fields, models, _
from odoo.exceptions import ValidationError

from ..models.common import require_assignment_manager


class FleetOneAssignmentCloseWizard(models.TransientModel):
    _name = "fleetone.assignment.close.wizard"
    _description = "FleetOne Close / Cancel Assignment"

    assignment_id = fields.Many2one(
        "fleetone.assignment",
        required=True,
        readonly=True,
        ondelete="cascade",
    )
    outcome = fields.Selection(
        [
            ("done", "Complete / Handover"),
            ("cancelled", "Cancel Assignment"),
        ],
        required=True,
        default="done",
    )
    close_datetime = fields.Datetime(
        required=True,
        default=fields.Datetime.now,
    )
    reason = fields.Text(required=True)
    clear_current_driver = fields.Boolean(
        string="Clear Unit Current Driver",
        default=True,
        help="Clear the canonical Fleet current-driver link when it still matches the closing Driver.",
    )

    def action_confirm(self):
        self.ensure_one()
        require_assignment_manager(self.env)
        if not self.reason or not self.reason.strip():
            raise ValidationError(_("A closing / cancellation reason is required."))

        if self.outcome == "done":
            self.assignment_id._close_assignment(
                self.close_datetime,
                self.reason,
                clear_current_driver=self.clear_current_driver,
            )
        else:
            self.assignment_id._cancel_assignment(
                self.close_datetime,
                self.reason,
                clear_current_driver=self.clear_current_driver,
            )

        return {
            "type": "ir.actions.act_window",
            "name": _("Assignment"),
            "res_model": "fleetone.assignment",
            "res_id": self.assignment_id.id,
            "view_mode": "form",
            "target": "current",
        }

