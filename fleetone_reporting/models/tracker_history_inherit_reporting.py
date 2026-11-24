
# -*- coding: utf-8 -*-
# Original FleetOne Reporting Tracker bridge contract preserved and hardened.

from odoo import api, fields, models, _
from odoo.exceptions import AccessError


class FleetoneTrackerHistory(models.Model):
    _inherit = "fleetone.tracker.history"

    reporting_bridge_enabled = fields.Boolean(
        string="Reporting Bridge Enabled", default=True,
        help="Enable safe reporting preparation from tracker history owner flow.",
    )
    reporting_bucket_date = fields.Date(
        string="Reporting Bucket Date", compute="_compute_reporting_bucket_date", store=True, index=True,
    )
    reporting_ready = fields.Boolean(
        string="Reporting Ready", compute="_compute_reporting_ready", store=True,
    )

    @api.depends("end_datetime", "start_datetime")
    def _compute_reporting_bucket_date(self):
        for record in self:
            bucket_dt = record.end_datetime or record.start_datetime
            record.reporting_bucket_date = fields.Datetime.to_datetime(bucket_dt).date() if bucket_dt else False

    @api.depends("reporting_bridge_enabled", "state", "tracker_rate_id", "reporting_bucket_date")
    def _compute_reporting_ready(self):
        for record in self:
            record.reporting_ready = bool(
                record.reporting_bridge_enabled
                and record.state == "closed"
                and record.reporting_bucket_date
                and record.tracker_rate_id
            )

    @api.model_create_multi
    def create(self, vals_list):
        if not self.env.su and any(
            "reporting_bridge_enabled" in vals and vals.get("reporting_bridge_enabled") is not True
            for vals in vals_list
        ):
            if not self.env.user.has_group("fleetone_reporting.group_fleetone_reporting_manager"):
                raise AccessError(_("Only a FleetOne Reporting Manager may disable the Tracker reporting bridge."))
        return super().create(vals_list)

    def write(self, vals):
        if "reporting_bridge_enabled" in vals and not self.env.su:
            if not self.env.user.has_group("fleetone_reporting.group_fleetone_reporting_manager"):
                raise AccessError(_("Only a FleetOne Reporting Manager may enable or disable the Tracker reporting bridge."))
        return super().write(vals)

    def _prepare_reporting_bridge_payload(self):
        self.ensure_one()
        payload = self._prepare_earnings_summary_payload()
        payload.update({
            "reporting_bucket_date": self.reporting_bucket_date.isoformat() if self.reporting_bucket_date else False,
            "reporting_ready": self.reporting_ready,
            "source_location_id": self.source_location_id.id or False,
            "source_location_code": self.source_location_code,
            "source_location_name": self.source_location_name,
            "location_type": self.location_type,
            "tracker_unit_code": self.tracker_unit_id.display_name if self.tracker_unit_id else False,
        })
        return payload

    def action_push_to_reporting_bridge(self):
        if not self.env.su and not self.env.user.has_group("fleetone_reporting.group_fleetone_reporting_analyst"):
            raise AccessError(_("FleetOne Reporting Analyst access is required to refresh Tracker reporting evidence."))
        ready_records = self.filtered(lambda r: r.reporting_ready)
        if ready_records:
            self.env["fleetone.tracker.rate.report.bridge"].build_from_tracker_history(ready_records)
        return True


