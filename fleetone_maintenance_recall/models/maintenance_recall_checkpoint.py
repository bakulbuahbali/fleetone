# -*- coding: utf-8 -*-
"""Immutable review snapshot for a canonical FleetOne Recall Campaign.

This model does not own Recall lifecycle.  It freezes maintenance-execution metrics
at a review point so operations, management and audit can compare what was known at
that time without rewriting Recall, Repair, Workshop, Alert or AI evidence.
"""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import is_internal, require_recall_viewer


class FleetOneMaintenanceRecallCheckpoint(models.Model):
    _name = "fleetone.maintenance.recall.checkpoint"
    _description = "FleetOne Maintenance Recall Review Checkpoint"
    _order = "reviewed_at desc, id desc"
    _rec_name = "name"

    name = fields.Char(string="Checkpoint No.", required=True, readonly=True, copy=False, index=True)
    campaign_id = fields.Many2one(
        "fleetone.recall.campaign",
        required=True,
        readonly=True,
        ondelete="restrict",
        index=True,
    )
    company_id = fields.Many2one("res.company", required=True, readonly=True, index=True)
    reviewed_at = fields.Datetime(required=True, readonly=True, index=True)
    reviewed_by_id = fields.Many2one("res.users", required=True, readonly=True, ondelete="restrict", index=True)
    priority = fields.Selection(
        [("normal", "Normal"), ("high", "High"), ("urgent", "Urgent"), ("critical", "Critical")],
        required=True,
        readonly=True,
        index=True,
    )
    campaign_state = fields.Selection(
        [
            ("draft", "Draft"),
            ("ready", "Ready"),
            ("active", "Active"),
            ("ready_to_close", "Ready to Close"),
            ("closed", "Closed"),
            ("cancelled", "Cancelled"),
        ],
        required=True,
        readonly=True,
        index=True,
    )
    attention_state = fields.Selection(
        [
            ("planning", "Planning"),
            ("on_track", "On Track"),
            ("attention", "Needs Attention"),
            ("critical", "Critical"),
            ("complete", "Complete"),
            ("cancelled", "Cancelled"),
        ],
        required=True,
        readonly=True,
        index=True,
    )
    next_review_date = fields.Date(readonly=True, index=True)
    unit_count = fields.Integer(readonly=True)
    pending_count = fields.Integer(readonly=True)
    action_created_count = fields.Integer(readonly=True)
    completed_count = fields.Integer(readonly=True)
    skipped_count = fields.Integer(readonly=True)
    cancelled_count = fields.Integer(readonly=True)
    overdue_unit_count = fields.Integer(readonly=True)
    completion_percent = fields.Float(readonly=True)
    repair_order_count = fields.Integer(readonly=True)
    tickler_count = fields.Integer(readonly=True)
    workshop_order_count = fields.Integer(readonly=True)
    open_workshop_order_count = fields.Integer(readonly=True)
    maintenance_history_count = fields.Integer(readonly=True)
    alert_count = fields.Integer(readonly=True)
    open_alert_count = fields.Integer(readonly=True)
    ai_prediction_count = fields.Integer(readonly=True)
    critical_ai_prediction_count = fields.Integer(readonly=True)
    integration_event_count = fields.Integer(readonly=True)
    note = fields.Text(readonly=True)

    _name_company_unique = models.Constraint(
        "UNIQUE(name, company_id)",
        "Maintenance Recall Checkpoint number must be unique per company.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal(self.env):
            raise AccessError(_("Maintenance Recall checkpoints are created only by the governed review workflow."))
        return super().create(vals_list)

    def write(self, vals):
        raise AccessError(_("Maintenance Recall checkpoint evidence is immutable."))

    def unlink(self):
        raise AccessError(_("Maintenance Recall checkpoint evidence is retained for auditability."))

    def action_open_campaign(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Recall Campaign"),
            "res_model": "fleetone.recall.campaign",
            "res_id": self.campaign_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_view_workshop_orders(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        return self.campaign_id.action_view_maintenance_workshop_orders()

    def action_view_alerts(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        return self.campaign_id.action_view_maintenance_alerts()

    def action_view_ai_predictions(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        return self.campaign_id.action_view_maintenance_ai_predictions()

    def action_view_integration_events(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        return self.campaign_id.action_view_maintenance_integration_events()
