# -*- coding: utf-8 -*-
"""Maintenance coordination extensions on the canonical Recall Campaign owner."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import is_internal, require_recall_user, require_recall_viewer, source_action


class FleetOneRecallCampaign(models.Model):
    _inherit = "fleetone.recall.campaign"

    maintenance_priority = fields.Selection(
        [("normal", "Normal"), ("high", "High"), ("urgent", "Urgent"), ("critical", "Critical")],
        string="Maintenance Priority",
        default="normal",
        required=True,
        tracking=True,
        index=True,
        help="Supplemental execution priority. Recall lifecycle and action type remain owned by fleetone_recall.",
    )
    maintenance_next_review_date = fields.Date(string="Next Maintenance Review", tracking=True, index=True)
    maintenance_last_reviewed_at = fields.Datetime(string="Last Maintenance Review", readonly=True, copy=False)
    maintenance_last_reviewed_by_id = fields.Many2one(
        "res.users",
        string="Last Reviewed By",
        readonly=True,
        copy=False,
        ondelete="set null",
    )
    maintenance_attention_state = fields.Selection(
        [
            ("planning", "Planning"),
            ("on_track", "On Track"),
            ("attention", "Needs Attention"),
            ("critical", "Critical"),
            ("complete", "Complete"),
            ("cancelled", "Cancelled"),
        ],
        string="Maintenance Attention",
        compute="_compute_maintenance_attention_state",
    )
    maintenance_checkpoint_count = fields.Integer(compute="_compute_maintenance_cross_domain_counts")
    maintenance_workshop_order_count = fields.Integer(compute="_compute_maintenance_cross_domain_counts")
    maintenance_open_workshop_order_count = fields.Integer(compute="_compute_maintenance_cross_domain_counts")
    maintenance_alert_count = fields.Integer(compute="_compute_maintenance_cross_domain_counts")
    maintenance_open_alert_count = fields.Integer(compute="_compute_maintenance_cross_domain_counts")
    maintenance_ai_prediction_count = fields.Integer(compute="_compute_maintenance_cross_domain_counts")
    maintenance_critical_ai_prediction_count = fields.Integer(compute="_compute_maintenance_cross_domain_counts")
    maintenance_integration_event_count = fields.Integer(compute="_compute_maintenance_cross_domain_counts")

    @api.depends(
        "state",
        "target_date",
        "unit_line_ids.state",
        "maintenance_priority",
        "maintenance_next_review_date",
    )
    def _compute_maintenance_attention_state(self):
        today = fields.Date.context_today(self)
        for campaign in self:
            if campaign.state == "closed":
                campaign.maintenance_attention_state = "complete"
            elif campaign.state == "cancelled":
                campaign.maintenance_attention_state = "cancelled"
            elif (
                campaign.maintenance_priority == "critical"
                or campaign.is_overdue
                or (
                    campaign.maintenance_next_review_date
                    and campaign.maintenance_next_review_date < today
                )
            ):
                campaign.maintenance_attention_state = "critical"
            elif campaign.state == "draft" or not campaign.unit_line_ids:
                campaign.maintenance_attention_state = "planning"
            elif campaign.action_created_count or campaign.pending_count:
                campaign.maintenance_attention_state = "attention"
            else:
                campaign.maintenance_attention_state = "on_track"

    def _compute_maintenance_cross_domain_counts(self):
        Checkpoint = self.env["fleetone.maintenance.recall.checkpoint"].sudo()
        Workshop = self.env["fleetone.workshop.order"].sudo()
        Alert = self.env["fleetone.alert.event"].sudo()
        Prediction = self.env["fleetone.ai.prediction"].sudo()
        Integration = self.env["fleetone.integration.event"].sudo()
        Repair = self.env["fleetone.repair.order"].sudo()
        for campaign in self:
            repair_ids = Repair.search([("recall_campaign_id", "=", campaign.id)]).ids
            vehicle_ids = campaign.unit_line_ids.mapped("vehicle_id").ids
            campaign.maintenance_checkpoint_count = Checkpoint.search_count([("campaign_id", "=", campaign.id)])
            workshop_domain = [("repair_order_id", "in", repair_ids)] if repair_ids else [("id", "=", 0)]
            campaign.maintenance_workshop_order_count = Workshop.search_count(workshop_domain)
            campaign.maintenance_open_workshop_order_count = Workshop.search_count(
                workshop_domain + [("state", "not in", ("done", "cancelled"))]
            )
            source_domain = [("source_model", "=", campaign._name), ("source_res_id", "=", campaign.id)]
            campaign.maintenance_alert_count = Alert.search_count(source_domain)
            campaign.maintenance_open_alert_count = Alert.search_count(
                source_domain + [("state", "in", ("open", "acknowledged"))]
            )
            prediction_domain = [("vehicle_id", "in", vehicle_ids), ("state", "=", "active")] if vehicle_ids else [("id", "=", 0)]
            campaign.maintenance_ai_prediction_count = Prediction.search_count(prediction_domain)
            campaign.maintenance_critical_ai_prediction_count = Prediction.search_count(
                prediction_domain + [("risk_band", "=", "critical")]
            )
            campaign.maintenance_integration_event_count = Integration.search_count(source_domain)

    def write(self, vals):
        editable_fields = {"maintenance_priority", "maintenance_next_review_date"}
        provenance_fields = {"maintenance_last_reviewed_at", "maintenance_last_reviewed_by_id"}
        if editable_fields.intersection(vals):
            require_recall_user(self.env)
        if provenance_fields.intersection(vals) and not is_internal(self.env):
            raise AccessError(_("Maintenance review provenance is written only by the governed review workflow."))
        return super().write(vals)

    def _maintenance_checkpoint_values(self, note=None):
        self.ensure_one()
        require_recall_user(self.env)
        self._compute_maintenance_cross_domain_counts()
        return {
            "name": self.env["ir.sequence"].next_by_code("fleetone.maintenance.recall.checkpoint") or "MRCHK",
            "campaign_id": self.id,
            "company_id": self.company_id.id,
            "reviewed_at": fields.Datetime.now(),
            "reviewed_by_id": self.env.user.id,
            "priority": self.maintenance_priority,
            "campaign_state": self.state,
            "attention_state": self.maintenance_attention_state,
            "next_review_date": self.maintenance_next_review_date,
            "unit_count": self.unit_count,
            "pending_count": self.pending_count,
            "action_created_count": self.action_created_count,
            "completed_count": self.completed_count,
            "skipped_count": self.skipped_count,
            "cancelled_count": self.cancelled_count,
            "overdue_unit_count": self.overdue_unit_count,
            "completion_percent": self.completion_percent,
            "repair_order_count": self.repair_order_count,
            "tickler_count": self.tickler_count,
            "workshop_order_count": self.maintenance_workshop_order_count,
            "open_workshop_order_count": self.maintenance_open_workshop_order_count,
            "maintenance_history_count": self.history_count,
            "alert_count": self.maintenance_alert_count,
            "open_alert_count": self.maintenance_open_alert_count,
            "ai_prediction_count": self.maintenance_ai_prediction_count,
            "critical_ai_prediction_count": self.maintenance_critical_ai_prediction_count,
            "integration_event_count": self.maintenance_integration_event_count,
            "note": note or False,
        }

    def action_open_maintenance_review_wizard(self):
        self.ensure_one()
        require_recall_user(self.env)
        return {
            "type": "ir.actions.act_window",
            "name": _("Review Maintenance Recall"),
            "res_model": "fleetone.maintenance.recall.review.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_campaign_id": self.id,
                "default_priority": self.maintenance_priority,
                "default_next_review_date": self.maintenance_next_review_date,
            },
        }

    def action_view_maintenance_checkpoints(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        return source_action(
            "fleetone.maintenance.recall.checkpoint",
            [("campaign_id", "=", self.id)],
            _("Maintenance Recall Checkpoints"),
        )

    def action_view_maintenance_workshop_orders(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        repair_ids = self.env["fleetone.repair.order"].search([("recall_campaign_id", "=", self.id)]).ids
        domain = [("repair_order_id", "in", repair_ids)] if repair_ids else [("id", "=", 0)]
        return source_action("fleetone.workshop.order", domain, _("Recall Workshop Orders"), "list,form")

    def action_view_maintenance_alerts(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        return source_action(
            "fleetone.alert.event",
            [("source_model", "=", self._name), ("source_res_id", "=", self.id)],
            _("Recall Alerts"),
            "list,kanban,form",
        )

    def action_view_maintenance_ai_predictions(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        vehicle_ids = self.unit_line_ids.mapped("vehicle_id").ids
        domain = [("vehicle_id", "in", vehicle_ids)] if vehicle_ids else [("id", "=", 0)]
        return source_action("fleetone.ai.prediction", domain, _("Recall Unit AI Predictions"), "list,kanban,form,pivot,graph")

    def action_view_maintenance_integration_events(self):
        self.ensure_one()
        require_recall_viewer(self.env)
        return source_action(
            "fleetone.integration.event",
            [("source_model", "=", self._name), ("source_res_id", "=", self.id)],
            _("Recall Integration Evidence"),
            "list,form",
        )
