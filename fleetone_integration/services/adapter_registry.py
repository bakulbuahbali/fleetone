# -*- coding: utf-8 -*-
"""Fixed FleetOne Integration adapter registry.

The registry is deliberately explicit. Administrators can select a reviewed adapter,
but cannot inject arbitrary models, domains, fields, Python, or ``safe_eval`` code.
Every outbound adapter points to an existing predecessor-owned model and exposes only
an allow-listed payload surface.
"""

# Exact compatibility payload published by the original active Integration #38 source.
TRACKER_UNIT_PAYLOAD_KEYS = (
    "tracker_unit_id", "vehicle_id", "vehicle_name", "vehicle_license_plate",
    "company_id", "status", "tracker_enabled", "current_location_code",
    "current_location_name", "last_transfer_datetime",
)

# Exact predecessor Tracker export contract, plus the three original Integration fields.
TRACKER_RATE_PAYLOAD_KEYS = (
    "id", "company_id", "company_name", "code", "name", "active", "rate_scope",
    "location_id", "location_code", "location_type", "billing_enabled", "billable_only",
    "billing_uom", "rate_amount", "minimum_amount", "maximum_amount",
    "grace_period_minutes", "minimum_billable_units", "maximum_billable_units",
    "rounding_method", "rounding_interval", "date_start", "date_end",
    "external_sync_enabled", "external_source", "external_reference",
)

DASHBOARD_WORKSPACE_PAYLOAD_KEYS = (
    "workspace", "company", "period", "tiles", "alerts", "recent_runs",
    "permissions", "refreshed_at",
)

OUTBOUND_ADAPTERS = {
    # Foundation / commercial masters
    "vendor": (
        "fleetone.vendor",
        ("code", "name", "active", "company_id", "compliance_status", "sync_state",
         "external_system", "external_id", "external_ref"),
    ),
    "cost_code": (
        "fleetone.cost.code",
        ("internal_account_code", "cost_category", "cost_type", "active", "company_id",
         "requires_approval", "approval_amount_threshold", "is_warranty"),
    ),
    # Unit / component / people / credentials
    "vehicle": (
        "fleet.vehicle",
        ("name", "license_plate", "fleetone_unit_id", "active", "state_id", "company_id",
         "fleetone_status_id", "fleetone_department_id", "fleetone_location_id",
         "integration_external_id"),
    ),
    "component": (
        "fleetone.vehicle.component",
        ("name", "internal_ref", "serial_number", "manufacturer", "model", "state",
         "vehicle_id", "component_type_id", "company_id", "install_date", "remove_date"),
    ),
    "driver": (
        "fleetone.driver",
        ("name", "code", "company_id", "state", "active", "employee_id", "partner_id"),
    ),
    "driver_license": (
        "fleetone.driver.license",
        ("code", "driver_id", "employee_id", "license_number", "license_type_id",
         "license_class", "issuing_authority", "compliance_status", "is_allowed_to_drive",
         "document_received", "renewal_cost", "currency_id"),
    ),
    "driver_certification": (
        "fleetone.driver.certification",
        ("code", "driver_id", "employee_id", "certification_type_id", "certificate_number",
         "compliance_status", "document_received", "renewal_cost", "currency_id"),
    ),
    "vehicle_license": (
        "fleetone.vehicle.license",
        ("vehicle_id", "registration_number", "card_number", "jurisdiction",
         "compliance_status", "document_received", "renewal_cost", "currency_id"),
    ),
    "document": (
        "fleetone.document",
        ("full_reference", "document_scope", "target_kind", "vehicle_id", "driver_id",
         "issue_date", "review_date", "compliance_state", "needs_attention", "priority",
         "responsible_id"),
    ),
    # Tracker / metering
    "tracker_unit": ("fleetone.tracker.unit", TRACKER_UNIT_PAYLOAD_KEYS),
    "tracker_rate": ("fleetone.tracker.rate", TRACKER_RATE_PAYLOAD_KEYS),
    "meter_reading": (
        "fleetone.vehicle.meter.line",
        ("date", "value", "effective_value", "delta", "source", "reference", "state",
         "validation_state", "vehicle_id", "company_id"),
    ),
    # Inventory / consumables / procurement
    "inventory_item": (
        "fleetone.inventory.master",
        ("part_id", "location_id", "warehouse_id", "bin_id", "company_id", "active",
         "quantity_on_hand", "available_quantity", "reserved_quantity", "incoming_quantity",
         "outgoing_quantity", "unit_cost", "average_cost", "stock_value", "currency_id"),
    ),
    "inventory_transfer": (
        "fleetone.inventory.transfer",
        ("external_reference", "source_location_id", "destination_location_id", "line_count",
         "total_quantity", "total_transfer_value", "currency_id", "picking_id"),
    ),
    "supplies_tx": (
        "fleetone.supplies.tx",
        ("external_reference", "employee_id", "recipient_id", "vehicle_id", "department_id",
         "source_location_id", "consumption_location_id", "line_count", "total_quantity",
         "total_issue_value", "currency_id", "picking_id"),
    ),
    "fluid_ticket": (
        "fleetone.fluid.ticket",
        ("name", "transaction_date", "state", "vehicle_id", "fluid_type_id", "quantity",
         "uom_id", "total_cost", "validation_state", "company_id", "external_reference"),
    ),
    "fuel_ticket": (
        "fleetone.fuel.ticket",
        ("name", "transaction_date", "source_kind", "external_reference", "vehicle_id",
         "driver_id", "fuel_type_id", "tank_id", "pump_id", "quantity", "uom_id",
         "total_cost", "state", "validation_state", "company_id"),
    ),
    "purchase_order": (
        "purchase.order",
        ("name", "partner_id", "date_order", "amount_total", "state", "company_id",
         "fleetone_integration_external_ref", "fleetone_integration_status"),
    ),
    "stock_picking": (
        "stock.picking",
        ("name", "origin", "scheduled_date", "date_done", "state", "company_id",
         "fleetone_integration_external_ref", "fleetone_integration_status"),
    ),
    "tire": (
        "fleetone.tire",
        ("tire_id", "serial_number", "state", "condition_state", "vehicle_id", "location_id",
         "company_id", "estimated_remaining_life_percent", "current_tread_depth",
         "minimum_tread_depth"),
    ),
    # Maintenance / workshop
    "pm_schedule": (
        "fleetone.vehicle.pm.schedule",
        ("name", "vehicle_id", "state", "due_status", "next_due_date", "next_due_miles",
         "next_due_hours", "data_quality_state", "company_id", "responsible_user_id"),
    ),
    "tickler": (
        "fleetone.vehicle.tickler",
        ("code", "name", "vehicle_id", "state", "status", "priority", "severity", "due_date",
         "owner_id", "responsible_id", "company_id"),
    ),
    "repair_order": (
        "fleetone.repair.order",
        ("name", "vehicle_id", "vendor_id", "state", "open_date", "close_date", "repair_type",
         "total_amount", "currency_id", "company_id", "responsible_user_id"),
    ),
    "workshop_order": (
        "fleetone.workshop.order",
        ("name", "repair_order_id", "vehicle_id", "site_id", "bay_id", "team_id", "state",
         "priority", "planned_start", "planned_end", "actual_start", "actual_end",
         "progress_percent", "qa_passed", "company_id"),
    ),
    "maintenance_history": (
        "fleetone.maintenance.history",
        ("name", "vehicle_id", "repair_order_id", "workshop_order_id", "vendor_id", "repair_type",
         "repair_state", "open_date", "close_date", "downtime_hours", "total_amount",
         "currency_id", "company_id", "sync_state"),
    ),
    "recall_campaign": (
        "fleetone.recall.campaign",
        ("name", "subject", "state", "launch_date", "target_date", "manufacturer_reference",
         "regulatory_reference", "unit_count", "completed_count", "overdue_unit_count",
         "completion_percent", "company_id", "responsible_user_id"),
    ),
    # Field operations / productivity / safety
    "assignment": (
        "fleetone.assignment",
        ("name", "title", "external_reference", "company_id", "state", "priority",
         "planned_start", "planned_end", "actual_start", "actual_end", "partner_id",
         "location_id", "completion_percent", "responsible_user_id"),
    ),
    "trip": (
        "fleetone.trip",
        ("name", "title", "external_reference", "vehicle_id", "driver_id", "state",
         "planned_start", "planned_end", "actual_start", "actual_end", "origin_location_id",
         "destination_location_id", "planned_distance", "actual_distance", "company_id"),
    ),
    "payroll_productivity": (
        "fleetone.payroll.productivity",
        ("period_id", "employee_id", "driver_id", "payroll_hours", "payroll_regular_hours",
         "payroll_overtime_hours", "repair_hours", "workshop_hours", "trip_hours",
         "assignment_hours", "productivity_percent", "coverage_percent", "company_id"),
    ),
    "violation": (
        "fleetone.driver.violation",
        ("name", "citation_number", "driver_id", "vehicle_id", "trip_id", "state", "severity",
         "violation_date", "fine_due_date", "total_cost", "total_points", "company_id",
         "responsible_user_id"),
    ),
    "tool_inventory": (
        "fleetone.tool.inventory",
        ("code", "name", "serial_number", "asset_tag", "state", "condition_state", "criticality",
         "current_employee_id", "current_vehicle_id", "fleetone_location_id", "company_id"),
    ),
    "tool_assignment": (
        "fleetone.tool.assignment",
        ("name", "external_reference", "state", "priority", "employee_id", "driver_id", "vehicle_id",
         "tool_kit_id", "assignment_datetime", "expected_return_datetime", "return_datetime",
         "completion_percent", "company_id"),
    ),
    # Governance
    "contract": (
        "fleetone.contract",
        ("name", "contract_code", "external_reference", "state", "partner_id", "vendor_id",
         "date_start", "date_end", "contract_value", "currency_id", "sla_enabled",
         "sla_availability_pct", "company_id"),
    ),
    "insurance_policy": (
        "fleetone.insurance.policy",
        ("name", "policy_number", "external_policy_number", "state", "insurer_id", "broker_id",
         "date_start", "date_end", "insured_value", "open_claim_count", "company_id"),
    ),
    "insurance_claim": (
        "fleetone.insurance.claim",
        ("claim_number", "external_claim_number", "policy_id", "vehicle_id", "driver_id", "state",
         "severity", "incident_datetime", "estimated_loss_amount", "claimed_amount", "approved_amount",
         "paid_amount", "outstanding_amount", "company_id"),
    ),
    "compliance_task": (
        "fleetone.compliance.task",
        ("name", "title", "state", "attention_state", "priority", "due_date", "vehicle_id", "driver_id",
         "employee_id", "contract_id", "score", "company_id", "assigned_user_id"),
    ),
    "compliance_finding": (
        "fleetone.compliance.violation",
        ("name", "title", "state", "severity", "detected_date", "due_date", "vehicle_id", "driver_id",
         "employee_id", "contract_id", "is_overdue", "company_id", "owner_user_id"),
    ),
    "compliance_incident": (
        "fleetone.compliance.incident",
        ("name", "title", "state", "severity", "incident_type", "incident_datetime", "vehicle_id",
         "driver_id", "assignment_id", "trip_id", "repair_order_id", "company_id", "owner_user_id"),
    ),
    "compliance_certification": (
        "fleetone.compliance.certification",
        ("name", "certificate_number", "certificate_scope", "state", "issuer", "issue_date", "date_start",
         "date_end", "is_expired", "days_to_expire", "vehicle_id", "driver_id", "employee_id",
         "contract_id", "company_id"),
    ),
    # Monitoring / analytics
    "alert_event": (
        "fleetone.alert.event",
        ("name", "title", "severity", "state", "source_type", "source_reference", "first_detected_at",
         "last_detected_at", "due_date", "occurrence_count", "responsible_user_id", "vehicle_id",
         "driver_id", "company_id"),
    ),
    "reporting_run": (
        "fleetone.reporting.run",
        ("name", "state", "report_id", "report_type", "date_from", "date_to", "requested_at",
         "started_at", "finished_at", "line_count", "exception_count", "amount_total", "quantity_total",
         "distance_total", "hours_total", "variance_total", "company_id"),
    ),
    "reporting_kpi_snapshot": (
        "fleetone.reporting.kpi.snapshot",
        ("snapshot_date", "kpi_id", "company_id", "value", "count_value", "monetary_value", "target_value",
         "variance_value", "meets_target", "direction_snapshot", "source_record_count", "generated_at"),
    ),
    "dashboard_workspace": ("fleetone.dashboard.workspace", DASHBOARD_WORKSPACE_PAYLOAD_KEYS),
    "dashboard_metric_snapshot": (
        "fleetone.dashboard.metric.snapshot",
        ("workspace_id", "tile_id", "company_id", "snapshot_date", "period_key", "date_from", "date_to",
         "value", "count_value", "monetary_value", "unit_label", "source_label", "status", "generated_at"),
    ),
}

OUTBOUND_SELECTION = [(key, key.replace("_", " ").title()) for key in OUTBOUND_ADAPTERS]

# Inbound mappings create transport-normalized values only. Owner models still validate
# every resulting business record when the event processor calls their secured APIs.
INBOUND_TARGETS = {
    "generic_webhook": {"external_event_id", "message", "reference"},
    "telemetry_gps": {
        "external_device_id", "timestamp", "latitude", "longitude", "speed_kph", "heading",
        "odometer", "engine_hours", "fuel_level", "ignition", "external_event_id",
    },
    "meter_reading": {
        "vehicle_external_id", "vehicle_license_plate", "value", "timestamp", "reference", "post",
    },
    "fuel_ticket": {
        "vehicle_external_id", "vehicle_license_plate", "fuel_type_code", "tank_code", "pump_code",
        "quantity", "transaction_date", "external_reference", "meter_reading", "external_unit_cost",
    },
    "purchase_ack": {"purchase_name", "external_reference", "status", "message"},
    "receipt_ack": {"picking_name", "external_reference", "status", "message"},
}

INBOUND_SELECTION = [(key, key.replace("_", " ").title()) for key in INBOUND_TARGETS]
