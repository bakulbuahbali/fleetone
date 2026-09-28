# -*- coding: utf-8 -*-
"""Manager close/abort confirmation with explicit reason."""

from odoo import fields, models, _
from odoo.exceptions import UserError

from ..models.common import require_recall_manager


class FleetOneRecallCloseWizard(models.TransientModel):
    _name = "fleetone.recall.close.wizard"
    _description = "Close Recall Campaign"

    campaign_id = fields.Many2one(
        "fleetone.recall.campaign",
        required=True,
        readonly=True,
        ondelete="cascade",
    )
    disposition = fields.Selection(
        [("close", "Close Completed Campaign"), ("cancel", "Cancel Campaign")],
        required=True,
        default="close",
    )
    reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one()
        require_recall_manager(self.env)
        reason = (self.reason or "").strip()
        if not reason:
            raise UserError(_("A closing or cancellation reason is required."))

        campaign = self.campaign_id
        campaign.unit_line_ids._sync_status_from_source()

        if self.disposition == "cancel":
            if campaign.unit_line_ids.filtered(lambda line: line.state == "action_created"):
                raise UserError(
                    _("Generated Repair Orders / Ticklers must be completed or cancelled before the campaign is cancelled.")
                )
            for line in campaign.unit_line_ids.filtered(lambda item: item.state == "pending"):
                line._internal_write({"state": "cancelled"})
            campaign._internal_write(
                {
                    "state": "cancelled",
                    "cancelled_date": fields.Date.context_today(campaign),
                    "cancel_reason": reason,
                }
            )
            campaign._create_event("cancelled", _("Recall Campaign cancelled: %s") % reason)
            return {"type": "ir.actions.act_window_close"}

        non_terminal = campaign.unit_line_ids.filtered(
            lambda line: line.state in ("pending", "action_created")
        )
        if non_terminal:
            raise UserError(
                _("%s Recall Unit(s) are still pending or active. Complete or explicitly skip them first.")
                % len(non_terminal)
            )
        if not campaign.unit_line_ids:
            raise UserError(_("A Recall Campaign without Units cannot be closed."))
        campaign._internal_write(
            {
                "state": "closed",
                "closed_date": fields.Date.context_today(campaign),
                "close_reason": reason,
            }
        )
        campaign._create_event("closed", _("Recall Campaign closed: %s") % reason)
        return {"type": "ir.actions.act_window_close"}

