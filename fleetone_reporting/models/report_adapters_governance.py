
# -*- coding: utf-8 -*-
"""Fixed commercial, insurance, compliance, tracker, and alert adapters."""

from odoo import models

from .common import field_value, first_text, as_float, fleet_vehicle_id, fleetone_driver_id, business_partner_id


class FleetoneReportingRunGovernance(models.Model):
    _inherit = "fleetone.reporting.run"

    def _adapter_tracker_revenue(self):
        self.ensure_one()
        rows = []
        records = self._search_source(
            "fleetone.tracker.history",
            [("reporting_ready", "=", True)],
            date_field="reporting_bucket_date",
            order="reporting_bucket_date desc, id desc",
        )
        if records:
            self.env["fleetone.tracker.rate.report.bridge"].sudo().build_from_tracker_history(records)
        for record in records:
            variance = field_value(record, "revenue_variance_amount", 0.0)
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "reporting_bucket_date", False),
                state=field_value(record, "earnings_computation_state", False),
                category=first_text(record, ["tracker_rate_id"], "Tracker"),
                hours=field_value(record, "effective_duration_hours", 0.0),
                quantity=field_value(record, "billable_units", 0.0),
                amount=field_value(record, "should_have_earned", 0.0),
                amount_secondary=field_value(record, "actual_revenue_amount", 0.0),
                variance_amount=variance,
                is_exception=abs(as_float(variance)) > 0.0001 or field_value(record, "earnings_computation_state", False) in {"error", "incomplete"},
            ))
        return rows

    def _adapter_contract(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.contract", order="date_end, contract_code, id")
        date_from, date_to = self._period_dates()
        for record in records:
            start = field_value(record, "date_start", False)
            end = field_value(record, "date_end", False)
            if start and start > date_to:
                continue
            if end and end < date_from:
                continue
            state = str(field_value(record, "state", "") or "").lower()
            expiring = bool(field_value(record, "is_expiring", False))
            rows.append(self._line_values(
                record,
                bucket_date=start or date_from,
                state=state,
                category=first_text(record, ["contract_type_id"], field_value(record, "commercial_basis", "Contract")),
                due_date=end,
                amount=field_value(record, "contract_value", 0.0),
                amount_secondary=field_value(record, "base_rate", 0.0),
                variance_amount=field_value(record, "penalty_rate", 0.0) if field_value(record, "penalty_enabled", False) else 0.0,
                percent_value=field_value(record, "sla_availability_pct", 0.0),
                quantity=field_value(record, "active_vehicle_count", 0),
                severity="warning" if expiring or state in {"on_hold", "expired"} else "info",
                is_exception=expiring or state in {"on_hold", "expired", "cancelled"},
                partner_id=business_partner_id(record),
            ))
        return rows

    def _adapter_insurance_policy(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.insurance.policy", order="date_end, policy_number, id")
        date_from, date_to = self._period_dates()
        for record in records:
            start = field_value(record, "date_start", False)
            end = field_value(record, "date_end", False)
            if start and start > date_to:
                continue
            if end and end < date_from:
                continue
            expired = bool(field_value(record, "is_expired", False))
            expiring = bool(field_value(record, "is_expiring", False))
            rows.append(self._line_values(
                record,
                bucket_date=start or date_from,
                state=field_value(record, "state", False),
                category="Insurance Policy",
                due_date=end,
                amount=field_value(record, "premium_total", 0.0),
                amount_secondary=field_value(record, "insured_value", 0.0),
                variance_amount=field_value(record, "unpaid_premium_total", 0.0),
                quantity=field_value(record, "open_claim_count", 0),
                severity="critical" if expired else "warning" if expiring else "info",
                is_exception=expired or expiring or bool(field_value(record, "open_claim_count", 0)) or as_float(field_value(record, "unpaid_premium_total", 0.0)) > 0,
            ))
        return rows

    def _adapter_insurance_claim(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.insurance.claim", date_field="incident_datetime", order="incident_datetime desc, id desc")
        for record in records:
            state = str(field_value(record, "state", "") or "").lower()
            outstanding = field_value(record, "outstanding_amount", 0.0)
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "incident_datetime", False),
                state=state,
                category=field_value(record, "claim_type", "Insurance Claim"),
                severity=field_value(record, "severity", False),
                amount=field_value(record, "claimed_amount", 0.0),
                amount_secondary=field_value(record, "paid_amount", 0.0),
                variance_amount=outstanding,
                quantity=field_value(record, "document_count", 0),
                is_exception=state not in {"closed", "rejected", "cancelled"} or as_float(outstanding) > 0.0,
            ))
        return rows

    def _adapter_compliance(self):
        self.ensure_one()
        rows = []
        tasks = self._search_source("fleetone.compliance.task", order="due_date, id")
        for record in tasks:
            overdue = bool(field_value(record, "is_overdue", False))
            attention = str(field_value(record, "attention_state", "") or "").lower()
            state = str(field_value(record, "state", "") or "").lower()
            exception = overdue or attention in {"warning", "critical", "attention"} or state in {"non_compliant", "failed"} or bool(field_value(record, "open_violation_count", 0))
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "evaluated_at", False) or self._period_dates()[1],
                state=state,
                category=first_text(record, ["category_id", "requirement_id"], "Compliance Task"),
                due_date=field_value(record, "due_date", False),
                percent_value=field_value(record, "score", 0.0),
                quantity=field_value(record, "open_violation_count", 0),
                quantity_secondary=field_value(record, "audit_count", 0),
                severity="critical" if overdue or state == "non_compliant" else "warning" if exception else "info",
                is_exception=exception,
                text_value=field_value(record, "evaluation_result", False),
            ))
        violations = self._search_source("fleetone.compliance.violation", date_field="detected_date", order="detected_date desc, id desc")
        for record in violations:
            state = str(field_value(record, "state", "") or "").lower()
            overdue = bool(field_value(record, "is_overdue", False))
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "detected_date", False),
                state=state,
                category="Compliance Violation",
                severity=field_value(record, "severity", False),
                due_date=field_value(record, "due_date", False),
                quantity=field_value(record, "event_count", 0),
                is_exception=overdue or state not in {"closed", "waived", "cancelled"},
                text_value=field_value(record, "corrective_action", False),
            ))
        incidents = self._search_source("fleetone.compliance.incident", date_field="incident_datetime", order="incident_datetime desc, id desc")
        for record in incidents:
            state = str(field_value(record, "state", "") or "").lower()
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "incident_datetime", False),
                state=state,
                category=field_value(record, "incident_type", "Compliance Incident"),
                severity=field_value(record, "severity", False),
                quantity=field_value(record, "event_count", 0),
                is_exception=state not in {"closed", "cancelled"},
                text_value=field_value(record, "immediate_action", False),
            ))
        return rows

    def _adapter_alerts(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.alert.event", date_field="first_detected_at", order="first_detected_at desc, id desc")
        for record in records:
            state = str(field_value(record, "state", "") or "").lower()
            severity = field_value(record, "severity", False)
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "first_detected_at", False),
                state=state,
                category=field_value(record, "source_type", "Alert"),
                severity=severity,
                due_date=field_value(record, "due_date", False),
                quantity=field_value(record, "occurrence_count", 0),
                quantity_secondary=field_value(record, "notification_count", 0),
                hours=field_value(record, "age_hours", 0.0),
                is_exception=state in {"open", "acknowledged"} or bool(field_value(record, "is_overdue", False)),
                text_value=field_value(record, "title", False),
                vehicle_id=fleet_vehicle_id(record),
                driver_id=fleetone_driver_id(record, self.company_id),
                partner_id=business_partner_id(record),
            ))
        return rows


