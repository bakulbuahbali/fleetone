

# -*- coding: utf-8 -*-

from odoo import _, fields, models
from odoo.exceptions import UserError


class FleetOneDriverStatusWizard(models.TransientModel):
    """Capture effective date and reason for controlled Driver lifecycle changes."""

    _name = "fleetone.driver.status.wizard"
    _description = "FleetOne Driver Status Change"

    driver_id = fields.Many2one(
        "fleetone.driver",
        required=True,
        readonly=True,
        ondelete="cascade",
    )
    target_state = fields.Selection(
        [
            ("on_leave", "On Leave"),
            ("suspended", "Suspended"),
            ("terminated", "Terminated"),
        ],
        required=True,
        readonly=True,
    )
    effective_date = fields.Date(
        default=fields.Date.context_today,
        required=True,
    )
    reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one()
        if not (self.reason or "").strip():
            raise UserError(_("A reason is required for this Driver lifecycle change."))
        self.driver_id._transition_state(
            self.target_state,
            reason=self.reason.strip(),
            effective_date=self.effective_date,
        )
        return {"type": "ir.actions.act_window_close"}



