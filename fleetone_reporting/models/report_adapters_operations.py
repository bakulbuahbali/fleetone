
# -*- coding: utf-8 -*-
"""Fixed operational reporting adapters.

Every method below names an owner model and its business evidence explicitly. There is no
user-supplied Python, domain expression, model name, or dynamic code execution.
"""

from datetime import timedelta
from odoo import fields, models

from .common import field_value, first_text, as_float, fleet_vehicle_id, fleetone_driver_id, business_partner_id


class FleetoneReportingRunOperations(models.Model):
    _inherit = "fleetone.reporting.run"

    def _adapter_unit_overview(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleet.vehicle", [("fleetone_unit_id", "!=", False)], order="id")
        for record in records:
            open_repairs = as_float(field_value(record, "fleetone_open_repair_count", 0))
            open_alerts = as_float(field_value(record, "fleetone_open_alert_count", 0))
            compliance_issues = as_float(field_value(record, "fleetone_compliance_issue_count", 0))
            rows.append(self._line_values(
                record,
                bucket_date=self._period_dates()[1],
                state=first_text(record, ["fleetone_status_id", "state"], False),
                category=first_text(record, ["fleetone_class_id"], "Unit"),
                quantity=open_repairs,
                quantity_secondary=open_alerts,
                amount=field_value(record, "fleetone_maintenance_total_cost", 0.0),
                percent_value=field_value(record, "fleetone_compliance_score", 0.0),
                is_exception=bool(open_repairs or open_alerts or compliance_issues),
                text_value=field_value(record, "fleetone_compliance_state", False),
            ))
        return rows

    def _adapter_component(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.component.registry", order="id")
        for record in records:
            warranty_status = field_value(record, "warranty_status", False)
            state = field_value(record, "state", False)
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "install_date", False) or self._period_dates()[1],
                state=state,
                category=first_text(record, ["category_id", "brand_id"], "Component"),
                distance=field_value(record, "usage_km", 0.0),
                hours=field_value(record, "usage_hours", 0.0),
                due_date=field_value(record, "warranty_end_date", False),
                is_exception=str(warranty_status or "").lower() in {"expired", "expiring", "warning"} or state in {"failed", "scrapped"},
                text_value=warranty_status,
                vehicle_id=fleet_vehicle_id(record),
            ))
        return rows

    def _adapter_driver_overview(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.driver", order="code, id")
        for record in records:
            eligible = bool(field_value(record, "operational_eligible", False))
            open_violations = as_float(field_value(record, "open_violation_count", 0))
            compliant = bool(field_value(record, "license_cert_operationally_compliant", True))
            rows.append(self._line_values(
                record,
                bucket_date=self._period_dates()[1],
                state=field_value(record, "state", False),
                category=field_value(record, "driver_type", "Driver"),
                quantity=open_violations,
                quantity_secondary=field_value(record, "violation_point_balance", 0.0),
                percent_value=field_value(record, "fleetone_compliance_score", 0.0),
                is_exception=(not eligible) or (not compliant) or bool(open_violations),
                text_value=field_value(record, "license_cert_compliance_status", False),
                driver_id=record.id,
            ))
        return rows

    def _adapter_vehicle_license(self):
        self.ensure_one()
        rows = []
        # Read the canonical owner once: delegated License and Permit children
        # share the same parent and must never be counted twice.
        records = self._search_source("fleetone.unit.license", date_field="expiry_date", order="expiry_date, id")
        for record in records:
            expired, expiring = self._expiry_flags(record)
            expired = expired or bool(field_value(record, "is_suspended", False))
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "issue_date", False) or field_value(record, "effective_date", False),
                state=field_value(record, "state", False) or field_value(record, "status", False),
                category=first_text(record, ["license_type_id", "permit_type_id"], "Unit License / Permit"),
                due_date=field_value(record, "expiry_date", False) or field_value(record, "renewal_date", False),
                severity="critical" if expired else "warning" if expiring else "info",
                is_exception=expired or expiring,
                text_value=first_text(record, ["license_number", "serial_number", "reference"], False),
            ))
        return rows

    def _adapter_driver_credential(self):
        self.ensure_one()
        rows = []
        for model_name in ("fleetone.driver.license", "fleetone.driver.certification", "fleetone.driver.medical"):
            model = self.env[model_name]
            date_field = "expiry_date" if "expiry_date" in model._fields else False
            records = self._search_source(model_name, date_field=date_field, order="id")
            for record in records:
                expired, expiring = self._expiry_flags(record)
                compliance = field_value(record, "result_state", False) or field_value(record, "compliance_status", False)
                exception = expired or expiring or str(compliance or "").lower() in {"non_compliant", "expired", "blocked", "unfit", "restricted"}
                driver_id = fleetone_driver_id(record, self.company_id)
                if not driver_id and "employee_id" in record._fields and record.employee_id:
                    driver = self.env["fleetone.driver"].sudo().search([("employee_id", "=", record.employee_id.id)], limit=1)
                    driver_id = driver.id
                rows.append(self._line_values(
                    record,
                    bucket_date=field_value(record, "issue_date", False) or field_value(record, "effective_date", False),
                    state=field_value(record, "state", False),
                    category=first_text(record, ["license_type_id", "certification_type_id", "medical_kind"], model_name),
                    due_date=field_value(record, "expiry_date", False) or field_value(record, "renewal_due_date", False),
                    severity="critical" if expired else "warning" if expiring else "info",
                    is_exception=exception,
                    text_value=compliance,
                    driver_id=driver_id,
                ))
        return rows

    def _adapter_documents(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.document", order="issue_date desc, id desc")
        for record in records:
            needs_attention = bool(field_value(record, "needs_attention", False))
            compliant = bool(field_value(record, "is_compliant", True))
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "issue_date", False) or field_value(record, "received_date", False),
                state=field_value(record, "compliance_state", False),
                category=field_value(record, "document_scope", "Document"),
                due_date=field_value(record, "review_date", False),
                severity=field_value(record, "priority", False),
                quantity=field_value(record, "attachment_count", 0),
                is_exception=needs_attention or not compliant,
                text_value=field_value(record, "full_reference", False),
            ))
        return rows

    def _adapter_meter_history(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.vehicle.meter.line", date_field="date", order="date desc, id desc")
        for record in records:
            validation = field_value(record, "validation_state", False)
            exception = str(validation or "").lower() not in {"", "valid", "validated", "ok", "posted"}
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "date", False),
                state=validation,
                category=first_text(record, ["meter_id"], "Meter"),
                quantity=field_value(record, "effective_value", field_value(record, "value", 0.0)),
                quantity_secondary=field_value(record, "effective_delta", field_value(record, "delta", 0.0)),
                is_exception=exception,
                text_value=field_value(record, "source", False),
            ))
        return rows

    def _adapter_pm_due(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.vehicle.pm.schedule", order="vehicle_id, service_level, repair_code, id")
        for record in records:
            due = str(field_value(record, "due_status", "") or "").lower()
            quality = str(field_value(record, "data_quality_state", "") or "").lower()
            exception = due in {"due", "overdue", "due_soon", "warning"} or quality not in {"", "ok", "valid", "good"}
            rows.append(self._line_values(
                record,
                bucket_date=self._period_dates()[1],
                state=field_value(record, "state", False),
                category=first_text(record, ["pm_group_id", "repair_code_id"], "PM"),
                quantity=field_value(record, "current_miles", 0.0),
                quantity_secondary=field_value(record, "current_hours", 0.0),
                due_date=field_value(record, "next_due_date", False),
                severity="critical" if due == "overdue" else "warning" if exception else "info",
                is_exception=exception,
                text_value=field_value(record, "due_status", False),
            ))
        return rows

    def _adapter_tickler(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.vehicle.tickler", order="due_date, id")
        for record in records:
            status = str(field_value(record, "status", "") or "").lower()
            state = str(field_value(record, "state", "") or "").lower()
            exception = status in {"overdue", "due", "warning", "escalated"} and state not in {"done", "cancelled"}
            rows.append(self._line_values(
                record,
                bucket_date=self._period_dates()[1],
                state=state,
                category=field_value(record, "tickler_type", "Tickler"),
                severity=field_value(record, "severity", False),
                due_date=field_value(record, "due_date", False),
                quantity=field_value(record, "days_to_due", 0.0),
                is_exception=exception,
                text_value=field_value(record, "description", False),
            ))
        return rows

    def _expiry_flags(self, record):
        expiry = field_value(record, "expiry_date", False)
        if not expiry:
            return False, False
        as_of = self._period_dates()[1]
        return expiry < as_of, as_of <= expiry <= as_of + timedelta(days=self.expiry_warning_days)

    def _adapter_repair(self):
        return self._repair_detail_rows()

    def _repair_detail_rows(self, maintenance_only=False):
        self.ensure_one()
        domain = [("state", "=", "closed")] if maintenance_only or self.repair_state_scope == "closed" else [("state", "!=", "cancelled")]
        if self.department_ids:
            domain.append(("department_id", "in", self.department_ids.ids))
        records = self._search_source("fleetone.repair.order", domain,
            date_field=self.repair_date_basis, order=self.repair_date_basis + " desc, id desc")
        rows = []
        for order in records:
            jobs = order.job_ids
            if self.repair_code_ids:
                jobs = jobs.filtered(lambda j: j.repair_code_id in self.repair_code_ids)
            if self.assembly_code_ids:
                jobs = jobs.filtered(lambda j: j.assembly_code_id in self.assembly_code_ids)
            if self.cost_code_ids:
                jobs = jobs.filtered(lambda j: j.cost_code_id in self.cost_code_ids)
            if self.location_ids:
                jobs = jobs.filtered(lambda j: (j.repair_location_id or order.location_id) in self.location_ids)
            for job in jobs:
                tax_base = 0.0
                if order.tax_code_id.apply_to_labor:
                    tax_base += job.labor_total
                if order.tax_code_id.apply_to_parts:
                    tax_base += sum(job.part_ids.filtered("taxable").mapped("subtotal"))
                allocated_tax = order.tax_amount * tax_base / order.taxable_amount if order.taxable_amount else 0.0
                inclusive = bool(order.tax_code_id.price_includes_tax)
                # Each job is exactly one fact. Never repeat the header total per job.
                rows.append(self._line_values(job, bucket_date=order[self.repair_date_basis],
                    state=order.state, category=job.assembly_code_id.display_name or job.repair_code_id.display_name,
                    quantity=1, quantity_secondary=len(job.part_ids),
                    amount=job.total_amount + (0 if inclusive else allocated_tax),
                    amount_secondary=job.labor_total, variance_amount=job.part_total,
                    hours=(order.actual_downtime_hours / len(order.job_ids)) if maintenance_only and order.job_ids else 0.0,
                    is_exception=order.state in ("waiting_parts", "waiting_vendor"),
                    text_value=order.name, note="Tax allocated by taxable job cost; downtime allocated equally across all jobs." +
                        (" Actual downtime not recorded for legacy service." if maintenance_only and not order.downtime_recorded else ""),
                    location_id=(job.repair_location_id or order.location_id).id,
                    repair_code_id=job.repair_code_id.id, assembly_code_id=job.assembly_code_id.id,
                    cost_code_id=job.cost_code_id.id, department_id=order.department_id.id))
        return rows

    def _adapter_workshop(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.workshop.order", date_field="planned_start", order="planned_start desc, id desc")
        for record in records:
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "actual_end", False) or field_value(record, "planned_start", False),
                state=field_value(record, "state", False),
                category=first_text(record, ["site_id", "team_id"], "Workshop"),
                hours=field_value(record, "approved_hours", 0.0),
                quantity_secondary=field_value(record, "assignment_count", 0),
                percent_value=field_value(record, "progress_percent", 0.0),
                is_exception=bool(field_value(record, "overdue", False)) or not bool(field_value(record, "qa_passed", True)),
                text_value="QA Passed" if field_value(record, "qa_passed", False) else "QA Pending/Failed",
            ))
        return rows

    def _adapter_maintenance(self):
        # Closed canonical service evidence, including the selected job dimensions.
        return self._repair_detail_rows(maintenance_only=True)

    def _adapter_recall(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.recall.campaign", date_field="launch_date", order="launch_date desc, id desc")
        for record in records:
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "launch_date", False),
                state=field_value(record, "state", False),
                category=field_value(record, "action_type", "Recall"),
                due_date=field_value(record, "target_date", False),
                quantity=field_value(record, "unit_count", 0),
                quantity_secondary=field_value(record, "pending_count", 0),
                percent_value=field_value(record, "completion_percent", 0.0),
                is_exception=bool(field_value(record, "is_overdue", False) or field_value(record, "overdue_unit_count", 0)),
                text_value=field_value(record, "manufacturer_reference", False),
            ))
        return rows

    def _adapter_assignment(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.assignment", date_field="planned_start", order="planned_start desc, id desc")
        for record in records:
            state = field_value(record, "state", False)
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "actual_start", False) or field_value(record, "planned_start", False),
                state=state,
                category="Assignment",
                percent_value=field_value(record, "completion_percent", 0.0),
                amount=field_value(record, "estimated_amount", 0.0),
                quantity=field_value(record, "trip_count", 0),
                is_exception=str(state or "").lower() in {"blocked", "cancelled", "overdue"},
            ))
        return rows

    def _adapter_trip(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.trip", date_field="planned_start", order="planned_start desc, id desc")
        for record in records:
            state = field_value(record, "state", False)
            on_time = field_value(record, "on_time", True)
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "actual_start", False) or field_value(record, "planned_start", False),
                state=state,
                category="Trip",
                distance=field_value(record, "actual_distance", 0.0),
                hours=field_value(record, "actual_duration_hours", 0.0),
                amount=field_value(record, "approved_expense_total", 0.0),
                quantity_secondary=field_value(record, "delay_minutes", 0.0),
                is_exception=(on_time is False) or str(state or "").lower() in {"cancelled", "blocked"},
                text_value="On Time" if on_time else "Delayed",
            ))
        return rows

    def _adapter_payroll_productivity(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.payroll.productivity", order="id desc")
        for record in records:
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "refreshed_at", False) or self._period_dates()[1],
                state="snapshot",
                category="Payroll Productivity",
                hours=field_value(record, "accounted_hours", 0.0),
                quantity_secondary=field_value(record, "unaccounted_hours", 0.0),
                amount=field_value(record, "payroll_cost", 0.0),
                percent_value=field_value(record, "productivity_percent", 0.0),
                is_exception=as_float(field_value(record, "unaccounted_hours", 0.0)) > 0.0,
                text_value=field_value(record, "coverage_percent", False),
                driver_id=fleetone_driver_id(record, self.company_id),
            ))
        return rows

    def _adapter_violation(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.driver.violation", date_field="violation_date", order="violation_date desc, id desc")
        for record in records:
            state = str(field_value(record, "state", "") or "").lower()
            overdue = bool(field_value(record, "fine_overdue", False) or field_value(record, "is_overdue", False))
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "violation_date", False),
                state=state,
                category=first_text(record, ["violation_code_id", "category_id"], "Violation"),
                severity=field_value(record, "severity", False),
                quantity=field_value(record, "total_points", 0.0),
                amount=field_value(record, "total_cost", 0.0),
                due_date=field_value(record, "fine_due_date", False),
                is_exception=overdue or state not in {"closed", "settled", "cancelled", "waived"},
            ))
        return rows


