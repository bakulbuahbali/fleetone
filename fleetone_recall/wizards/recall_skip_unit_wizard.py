# -*- coding: utf-8 -*-
"""Manager-only exception workflow for skipping recall Units with evidence."""

from odoo import fields, models, _
from odoo.exceptions import UserError

from ..models.common import require_recall_manager


class FleetOneRecallSkipUnitWizard(models.TransientModel):
    _name = "fleetone.recall.skip.unit.wizard"
    _description = "Skip Recall Unit"

    line_ids = fields.Many2many(
        "fleetone.recall.unit.line",
        "fo_recall_skip_line_rel",
        "wizard_id",
        "line_id",
        string="Recall Units",
        required=True,
    )
    reason = fields.Text(required=True)

    def action_skip(self):
        self.ensure_one()
        require_recall_manager(self.env)
        reason = (self.reason or "").strip()
        if not reason:
            raise UserError(_("A meaningful skip reason is required."))
        for line in self.line_ids:
            if line.state != "pending" or line.generated_ro_id or line.generated_tickler_id:
                raise UserError(_("Only Pending Recall Units without generated actions may be skipped."))
            line._internal_write(
                {
                    "state": "skipped",
                    "skip_reason": reason,
                    "skipped_at": fields.Datetime.now(),
                    "skipped_by_id": self.env.user.id,
                }
            )
            line.campaign_id._create_event(
                "unit_skipped",
                _("Unit %s skipped: %s") % (line.unit_id_snapshot, reason),
                unit_line=line,
            )
        self.line_ids.mapped("campaign_id")._try_mark_ready_to_close()
        return {"type": "ir.actions.act_window_close"}

