
# -*- coding: utf-8 -*-
"""Preserved Tracker Rate reporting bridge, hardened for idempotent rebuilds."""

from odoo import api, fields, models, _
from odoo.exceptions import AccessError, ValidationError

from .common import internal_context, is_internal, as_float


class FleetoneTrackerRateReportBridge(models.Model):
    _name = "fleetone.tracker.rate.report.bridge"
    _description = "FleetOne Tracker Rate Reporting Bridge"
    _order = "report_date desc, company_id, tracker_rate_code, id"

    # Original #36 public bridge fields — preserved.
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True)
    currency_id = fields.Many2one("res.currency", related="company_id.currency_id", store=True, readonly=True)
    report_date = fields.Date(required=True, default=lambda self: fields.Date.context_today(self), index=True)
    tracker_rate_id = fields.Many2one("fleetone.tracker.rate", index=True)
    tracker_rate_code = fields.Char(string="Rate Code", index=True)
    tracker_rate_name = fields.Char(string="Rate Name")
    location_id = fields.Many2one("fleetone.tracker.location", string="Tracker Location", index=True)
    location_type = fields.Selection(
        [("customer", "Customer"), ("vendor", "Vendor"), ("location", "Location"), ("shop", "Shop"), ("yard", "Yard"), ("other", "Other")],
        index=True,
    )
    history_count = fields.Integer(default=0)
    total_duration_hours = fields.Float(digits=(16, 4), default=0.0)
    total_effective_duration_hours = fields.Float(digits=(16, 4), default=0.0)
    total_billable_units = fields.Float(digits=(16, 4), default=0.0)
    total_should_have_earned = fields.Monetary(currency_field="currency_id", default=0.0)
    prepared_for_actual_revenue_bridge = fields.Boolean(default=True)

    # Hardened no-loss completion using the Contract-owned actual-revenue bridge.
    total_actual_revenue_amount = fields.Monetary(currency_field="currency_id", default=0.0)
    total_revenue_variance_amount = fields.Monetary(currency_field="currency_id", default=0.0)
    last_built_at = fields.Datetime(readonly=True, copy=False)

    _uniq_tracker_reporting_bridge = models.Constraint(
        "UNIQUE(company_id, report_date, tracker_rate_code, location_id)",
        "Tracker reporting bucket must be unique for company, date, rate, and location.",
    )

    @api.constrains("company_id", "report_date", "tracker_rate_code", "location_id")
    def _check_nullable_bucket_uniqueness(self):
        for record in self:
            domain = [
                ("id", "!=", record.id),
                ("company_id", "=", record.company_id.id),
                ("report_date", "=", record.report_date),
                ("tracker_rate_code", "=", record.tracker_rate_code),
                ("location_id", "=", record.location_id.id if record.location_id else False),
            ]
            if self.search_count(domain):
                raise ValidationError(_("An equivalent Tracker reporting bucket already exists."))

    @api.model
    def _prepare_bridge_vals_from_history(self, history_record):
        """Preserved original helper and original 12-key payload contract."""
        location = False
        if hasattr(history_record, "_get_history_location_for_rating"):
            location = history_record._get_history_location_for_rating()

        company = self.env.company
        if hasattr(history_record, "_get_history_company_for_rating"):
            company = history_record._get_history_company_for_rating() or self.env.company

        report_date = fields.Date.context_today(self)
        if hasattr(history_record, "_get_history_end_datetime_for_rating"):
            end_dt = history_record._get_history_end_datetime_for_rating()
            if end_dt:
                report_date = fields.Datetime.to_datetime(end_dt).date()
        elif getattr(history_record, "reporting_bucket_date", False):
            report_date = history_record.reporting_bucket_date

        duration = getattr(history_record, "duration_hours_for_billing", False)
        if duration is False:
            duration = getattr(history_record, "duration_hours", 0.0)

        return {
            "company_id": company.id,
            "report_date": report_date,
            "tracker_rate_id": history_record.tracker_rate_id.id or False,
            "tracker_rate_code": history_record.tracker_rate_code,
            "tracker_rate_name": history_record.tracker_rate_name,
            "location_id": location.id if location else False,
            "location_type": location.location_type if location else False,
            "history_count": 1,
            "total_duration_hours": duration,
            "total_effective_duration_hours": history_record.effective_duration_hours,
            "total_billable_units": history_record.billable_units,
            "total_should_have_earned": history_record.should_have_earned,
        }

    @api.model
    def _bucket_domain(self, vals):
        return [
            ("company_id", "=", vals["company_id"]),
            ("reporting_bucket_date", "=", vals["report_date"]),
            ("tracker_rate_code", "=", vals["tracker_rate_code"]),
            ("location_id", "=", vals["location_id"]),
            ("reporting_ready", "=", True),
        ]

    @api.model
    def build_from_tracker_history(self, history_records):
        """Idempotently rebuild every impacted rate/date/location bucket.

        The historical implementation incremented existing totals and therefore doubled KPI
        values when the same history was pushed twice. This implementation preserves the
        public method and bridge fields while recomputing each impacted bucket from owner
        history facts.
        """
        if not (self.env.su or is_internal(self.env)) and not self.env.user.has_group(
            "fleetone_reporting.group_fleetone_reporting_analyst"
        ):
            raise AccessError(_("FleetOne Reporting Analyst access is required to rebuild Tracker reporting evidence."))
        bridge_model = self.sudo().with_context(**internal_context())
        history_model = self.env["fleetone.tracker.history"].sudo()
        impacted = {}
        for history in history_records.filtered(lambda h: getattr(h, "tracker_rate_code", False)):
            vals = self._prepare_bridge_vals_from_history(history)
            key = (vals["company_id"], vals["report_date"], vals["tracker_rate_code"], vals["location_id"])
            impacted[key] = vals

        for vals in impacted.values():
            histories = history_model.search(self._bucket_domain(vals))
            totals = {
                "history_count": len(histories),
                "total_duration_hours": sum(as_float(getattr(h, "duration_hours_for_billing", getattr(h, "duration_hours", 0.0))) for h in histories),
                "total_effective_duration_hours": sum(as_float(h.effective_duration_hours) for h in histories),
                "total_billable_units": sum(as_float(h.billable_units) for h in histories),
                "total_should_have_earned": sum(as_float(h.should_have_earned) for h in histories),
                "total_actual_revenue_amount": sum(as_float(getattr(h, "actual_revenue_amount", 0.0)) for h in histories),
                "total_revenue_variance_amount": sum(as_float(getattr(h, "revenue_variance_amount", 0.0)) for h in histories),
                "last_built_at": fields.Datetime.now(),
            }
            domain = [
                ("company_id", "=", vals["company_id"]),
                ("report_date", "=", vals["report_date"]),
                ("tracker_rate_code", "=", vals["tracker_rate_code"]),
                ("location_id", "=", vals["location_id"]),
            ]
            existing = bridge_model.search(domain, limit=1)
            write_vals = dict(vals, **totals)
            if existing:
                existing.write(write_vals)
            else:
                bridge_model.create(write_vals)
        return True

    @api.model_create_multi
    def create(self, vals_list):
        if not is_internal(self.env):
            raise AccessError(_("Tracker reporting bridge rows are generated by the Reporting engine."))
        return super().create(vals_list)

    def write(self, vals):
        if not is_internal(self.env):
            raise AccessError(_("Tracker reporting bridge totals are generated evidence."))
        return super().write(vals)

    def unlink(self):
        if not is_internal(self.env):
            raise AccessError(_("Tracker reporting bridge rows are generated evidence."))
        return super().unlink()

    def action_open_tracker_rate(self):
        self.ensure_one()
        if not self.tracker_rate_id:
            return True
        return {
            "type": "ir.actions.act_window", "name": self.tracker_rate_id.display_name,
            "res_model": "fleetone.tracker.rate", "res_id": self.tracker_rate_id.id,
            "view_mode": "form", "target": "current",
        }

    def action_open_tracker_history(self):
        self.ensure_one()
        action = self.env.ref("fleetone_tracker.action_fleetone_tracker_history").read()[0]
        action["domain"] = [
            ("company_id", "=", self.company_id.id),
            ("reporting_bucket_date", "=", self.report_date),
            ("tracker_rate_code", "=", self.tracker_rate_code),
            ("location_id", "=", self.location_id.id if self.location_id else False),
        ]
        return action


