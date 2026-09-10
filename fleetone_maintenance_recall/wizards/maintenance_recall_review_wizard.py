# -*- coding: utf-8 -*-
"""Bounded operator wizard that snapshots a maintenance recall review."""

from odoo import fields, models, _

from ..models.common import internal_context, require_recall_user


class FleetOneMaintenanceRecallReviewWizard(models.TransientModel):
    _name = "fleetone.maintenance.recall.review.wizard"
    _description = "Review Maintenance Recall"

    campaign_id = fields.Many2one("fleetone.recall.campaign", required=True, readonly=True)
    priority = fields.Selection(
        [("normal", "Normal"), ("high", "High"), ("urgent", "Urgent"), ("critical", "Critical")],
        required=True,
        default="normal",
    )
    next_review_date = fields.Date(string="Next Review")
    note = fields.Text(string="Review Note", required=True)

    def action_confirm(self):
        self.ensure_one()
        require_recall_user(self.env)
        campaign = self.campaign_id

        # Synchronize through the canonical Recall owner before freezing the checkpoint.
        campaign.action_sync_progress()
        campaign.with_context(**internal_context()).write(
            {
                "maintenance_priority": self.priority,
                "maintenance_next_review_date": self.next_review_date,
                "maintenance_last_reviewed_at": fields.Datetime.now(),
                "maintenance_last_reviewed_by_id": self.env.user.id,
            }
        )
        values = campaign._maintenance_checkpoint_values(note=self.note)
        checkpoint = self.env["fleetone.maintenance.recall.checkpoint"].with_context(
            **internal_context()
        ).create(values)
        return {
            "type": "ir.actions.act_window",
            "name": _("Maintenance Recall Checkpoint"),
            "res_model": "fleetone.maintenance.recall.checkpoint",
            "res_id": checkpoint.id,
            "view_mode": "form",
            "target": "current",
        }
