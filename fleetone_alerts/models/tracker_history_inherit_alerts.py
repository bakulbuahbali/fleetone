# -*- coding: utf-8 -*-
# Active predecessor contract preserved from the supplied FleetOne Alerts source.

from odoo import api, fields, models, _
from odoo.exceptions import AccessError

from .common import require_alert_manager


class FleetoneTrackerHistory(models.Model):
    _inherit = "fleetone.tracker.history"

    alerts_bridge_enabled = fields.Boolean(
        string="Alerts Bridge Enabled",
        default=True,
        help="Enable safe preparation for reminder and anomaly alerts based on tracker history.",
    )
    alert_candidate_state = fields.Selection(
        selection=[("none", "None"), ("info", "Info"), ("warning", "Warning"), ("critical", "Critical")],
        string="Alert Candidate State",
        compute="_compute_alert_candidate_state",
        store=True,
    )
    alert_candidate_note = fields.Text(
        string="Alert Candidate Note",
        compute="_compute_alert_candidate_note",
        store=True,
    )

    @api.depends("alerts_bridge_enabled", "state", "duration_hours", "earnings_computation_state", "close_reason")
    def _compute_alert_candidate_state(self):
        for record in self:
            if not record.alerts_bridge_enabled:
                record.alert_candidate_state = "none"
            elif record.earnings_computation_state == "error":
                record.alert_candidate_state = "critical"
            elif record.state == "open" and record.duration_hours > 72:
                record.alert_candidate_state = "warning"
            elif record.close_reason == "billing_cutoff":
                record.alert_candidate_state = "info"
            else:
                record.alert_candidate_state = "none"

    @api.depends("alert_candidate_state", "state", "duration_hours", "earnings_computation_state", "close_reason")
    def _compute_alert_candidate_note(self):
        for record in self:
            if record.alert_candidate_state == "critical":
                record.alert_candidate_note = _("Billing computation failed and should be reviewed.")
            elif record.alert_candidate_state == "warning":
                record.alert_candidate_note = _("Open history has remained active for a long duration.")
            elif record.alert_candidate_state == "info":
                record.alert_candidate_note = _("History was closed due to billing cutoff.")
            else:
                record.alert_candidate_note = False

    @api.model_create_multi
    def create(self, vals_list):
        """Prevent alert monitoring from being disabled during source creation."""
        if (
            not self.env.is_superuser()
            and any(
                "alerts_bridge_enabled" in vals
                and vals.get("alerts_bridge_enabled") is not True
                for vals in vals_list
            )
        ):
            require_alert_manager(self.env)
        return super().create(vals_list)

    def write(self, vals):
        """Protect the alert opt-out from ordinary Tracker writes.

        The field is preserved exactly from the active predecessor contract,
        but disabling monitoring is an Alerts governance decision rather than
        a cosmetic form edit.
        """
        if "alerts_bridge_enabled" in vals and not self.env.is_superuser():
            require_alert_manager(self.env)
        return super().write(vals)

    def _prepare_alert_bridge_payload(self):
        self.ensure_one()
        return {
            "history_id": self.id,
            "history_code": self.code,
            "company_id": self.company_id.id,
            "tracker_unit_id": self.tracker_unit_id.id,
            "location_id": self.location_id.id,
            "state": self.state,
            "duration_hours": self.duration_hours,
            "close_reason": self.close_reason,
            "earnings_computation_state": self.earnings_computation_state,
            "alert_candidate_state": self.alert_candidate_state,
            "alert_candidate_note": self.alert_candidate_note,
        }

    def action_generate_fleetone_alert(self):
        self.ensure_one()
        return self.env["fleetone.alert.rule"]._run_source_now("tracker_history", self._name, self.id)

