# -*- coding: utf-8 -*-
"""Fixed cost, inventory, purchasing, tire, tool, and supplier adapters."""

from odoo import models

from .common import field_value, first_m2o_id, first_text, as_float


class FleetoneReportingRunAssets(models.Model):
    _inherit = "fleetone.reporting.run"

    def _adapter_cost_analytics(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.cost.analytics", order="year desc, month desc, id desc")
        date_from, date_to = self._period_dates()
        for record in records:
            period_start = field_value(record, "period_start", False)
            period_end = field_value(record, "period_end", False)
            if period_start and period_end and (period_end < date_from or period_start > date_to):
                continue
            rows.append(self._line_values(
                record,
                bucket_date=period_end or period_start,
                state="locked" if field_value(record, "is_locked", False) else "open",
                category=field_value(record, "source", "Cost"),
                quantity=field_value(record, "total_count", 0),
                distance=field_value(record, "total_distance_km", 0.0),
                hours=field_value(record, "total_engine_hours", 0.0),
                amount=field_value(record, "total_amount_company", 0.0),
                amount_secondary=field_value(record, "cost_per_km", 0.0),
                variance_amount=field_value(record, "cost_per_hour", 0.0),
                is_exception=False,
                vehicle_id=first_m2o_id(record, ["vehicle_id"]),
            ))
        return rows

    def _adapter_inventory(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.inventory.master", order="location_id, part_id, id")
        for record in records:
            low = bool(field_value(record, "is_low_stock", False))
            rows.append(self._line_values(
                record,
                bucket_date=self._period_dates()[1],
                state="low_stock" if low else "available",
                category=first_text(record, ["part_id", "product_id"], "Inventory"),
                quantity=field_value(record, "quantity_on_hand", 0.0),
                quantity_secondary=field_value(record, "available_quantity", 0.0),
                amount=field_value(record, "stock_value", 0.0),
                amount_secondary=field_value(record, "average_cost", field_value(record, "unit_cost", 0.0)),
                variance_amount=field_value(record, "suggested_order_qty", 0.0),
                severity="warning" if low else "info",
                is_exception=low,
            ))
        return rows

    def _adapter_fluid(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.fluid.ticket", date_field="transaction_date", order="transaction_date desc, id desc")
        for record in records:
            validation = str(field_value(record, "validation_state", "") or "").lower()
            state = field_value(record, "state", False)
            exception = validation not in {"", "valid", "validated", "ok", "posted"}
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "transaction_date", False),
                state=state,
                category=first_text(record, ["fluid_type_id"], field_value(record, "fluid_category", "Fluid")),
                quantity=field_value(record, "quantity", 0.0),
                quantity_secondary=field_value(record, "meter_delta", 0.0),
                amount=field_value(record, "total_cost", 0.0),
                amount_secondary=field_value(record, "cost_per_meter_unit", 0.0),
                percent_value=field_value(record, "consumption_per_100", 0.0),
                severity="warning" if exception else "info",
                is_exception=exception,
                text_value=validation,
            ))
        return rows

    def _adapter_fuel(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.fuel.ticket", date_field="transaction_date", order="transaction_date desc, id desc")
        for record in records:
            anomaly = bool(field_value(record, "anomaly", False))
            validation = field_value(record, "validation_state", False)
            efficiency = field_value(record, "mpg", 0.0) or field_value(record, "gph", 0.0)
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "transaction_date", False),
                state=field_value(record, "state", False),
                category=first_text(record, ["fuel_type_id"], "Fuel"),
                quantity=field_value(record, "quantity", 0.0),
                quantity_secondary=field_value(record, "meter_delta", 0.0),
                amount=field_value(record, "total_cost", 0.0),
                amount_secondary=field_value(record, "cost_per_meter_unit", 0.0),
                percent_value=efficiency,
                severity="warning" if anomaly else "info",
                is_exception=anomaly,
                text_value=f"{field_value(record, 'efficiency_mode', '')}: {efficiency}" if efficiency else validation,
            ))
        return rows

    def _adapter_transfer(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.inventory.transfer", date_field="transaction_date", order="transaction_date desc, id desc")
        for record in records:
            state = field_value(record, "state", False)
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "transaction_date", False),
                state=state,
                category="Inventory Transfer",
                quantity=field_value(record, "total_quantity", 0.0),
                amount=field_value(record, "total_transfer_value", 0.0),
                quantity_secondary=field_value(record, "line_count", 0),
                is_exception=str(state or "").lower() in {"cancelled", "failed"},
                text_value=field_value(record, "external_reference", False),
            ))
        return rows

    def _adapter_supplies(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.supplies.tx", date_field="transaction_date", order="transaction_date desc, id desc")
        for record in records:
            state = field_value(record, "state", False)
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "transaction_date", False),
                state=state,
                category=field_value(record, "purpose", "Supplies"),
                quantity=field_value(record, "total_quantity", 0.0),
                amount=field_value(record, "total_issue_value", 0.0),
                quantity_secondary=field_value(record, "line_count", 0),
                is_exception=str(state or "").lower() in {"cancelled", "failed"},
            ))
        return rows

    def _adapter_purchase(self):
        self.ensure_one()
        rows = []
        records = self._search_source("purchase.order", date_field="date_order", order="date_order desc, id desc")
        for record in records:
            state = field_value(record, "state", False)
            managed = bool(field_value(record, "fleetone_purchase_managed", False))
            if not managed and "fleetone_purchase_managed" in record._fields:
                continue
            ordered = field_value(record, "fleetone_total_ordered_qty", 0.0)
            received = field_value(record, "fleetone_total_received_qty", 0.0)
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "date_order", False),
                state=field_value(record, "fleetone_lifecycle_state", state),
                category="Purchase Order",
                quantity=ordered,
                quantity_secondary=received,
                amount=field_value(record, "fleetone_total_with_freight", field_value(record, "amount_total", 0.0)),
                amount_secondary=field_value(record, "fleetone_freight_amount", 0.0),
                variance_amount=as_float(ordered) - as_float(received),
                is_exception=as_float(ordered) > as_float(received) and str(state or "").lower() in {"purchase", "done"},
                partner_id=first_m2o_id(record, ["partner_id"]),
                vehicle_id=first_m2o_id(record, ["fleetone_vehicle_id"]),
            ))
        return rows

    def _adapter_tire(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.tire", order="tire_id, id")
        for record in records:
            condition = str(field_value(record, "condition_state", "") or "").lower()
            exception = condition in {"warning", "replace", "critical", "unsafe", "failed"}
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "last_inspection_date", False) or field_value(record, "in_service_date", False) or self._period_dates()[1],
                state=field_value(record, "state", False),
                category=first_text(record, ["manufacturer_id", "definition_id"], "Tire"),
                distance=field_value(record, "actual_distance", field_value(record, "distance_accumulated", 0.0)),
                amount=field_value(record, "lifecycle_cost", 0.0),
                amount_secondary=field_value(record, "cost_per_distance", 0.0),
                variance_amount=field_value(record, "retread_cost_total", 0.0) + field_value(record, "flat_cost_total", 0.0),
                percent_value=field_value(record, "estimated_remaining_life_percent", 0.0),
                severity="critical" if condition in {"critical", "unsafe", "replace"} else "warning" if exception else "info",
                is_exception=exception,
                text_value=field_value(record, "condition_state", False),
            ))
        return rows

    def _adapter_tool(self):
        self.ensure_one()
        rows = []
        inventory = self._search_source("fleetone.tool.inventory", order="code, id")
        for record in inventory:
            overdue = bool(field_value(record, "is_overdue_calibration", False) or field_value(record, "is_overdue_maintenance", False))
            condition = str(field_value(record, "condition_state", "") or "").lower()
            exception = overdue or condition in {"poor", "unsafe", "damaged", "replace"}
            rows.append(self._line_values(
                record,
                bucket_date=self._period_dates()[1],
                state=field_value(record, "state", False),
                category=field_value(record, "category", "Tool Inventory"),
                amount=field_value(record, "replacement_cost", 0.0),
                amount_secondary=field_value(record, "purchase_price", 0.0),
                quantity=field_value(record, "open_assignment_count", 0),
                due_date=field_value(record, "calibration_due_date", False) or field_value(record, "maintenance_due_date", False),
                severity="warning" if exception else "info",
                is_exception=exception,
                vehicle_id=first_m2o_id(record, ["current_vehicle_id"]),
            ))
        assignments = self._search_source("fleetone.tool.assignment", date_field="planned_issue_datetime", order="planned_issue_datetime desc, id desc")
        for record in assignments:
            overdue = bool(field_value(record, "is_overdue", False))
            rows.append(self._line_values(
                record,
                bucket_date=field_value(record, "issue_datetime", False) or field_value(record, "planned_issue_datetime", False),
                state=field_value(record, "state", False),
                category="Tool Assignment",
                quantity=field_value(record, "line_count", 0),
                quantity_secondary=field_value(record, "missing_line_count", 0),
                percent_value=field_value(record, "completion_percent", 0.0),
                due_date=field_value(record, "expected_return_datetime", False),
                severity="warning" if overdue else "info",
                is_exception=overdue or bool(field_value(record, "missing_line_count", 0)),
            ))
        return rows

    def _adapter_vendor(self):
        self.ensure_one()
        rows = []
        records = self._search_source("fleetone.vendor", order="code, id")
        for record in records:
            compliance = str(field_value(record, "compliance_status", "") or "").lower()
            exception = compliance in {"non_compliant", "blocked", "expired", "suspended"}
            rows.append(self._line_values(
                record,
                bucket_date=self._period_dates()[1],
                state=field_value(record, "compliance_status", False),
                category="Vendor",
                quantity=field_value(record, "purchase_order_count", 0),
                quantity_secondary=field_value(record, "rating_count", 0),
                percent_value=field_value(record, "rating_avg", 0.0),
                amount=field_value(record, "labor_rate", 0.0),
                amount_secondary=field_value(record, "parts_markup_pct", 0.0),
                severity="critical" if compliance in {"blocked", "suspended"} else "warning" if exception else "info",
                is_exception=exception,
                partner_id=first_m2o_id(record, ["partner_id"]),
            ))
        return rows
