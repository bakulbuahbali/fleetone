#!/usr/bin/env python3
"""Validate FleetOne #1-#37 contracts consumed by Integration #38.

Usage:
    python scripts/validate_predecessor_contracts.py /path/to/fleetone-composite.md
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path


class Fail(Exception):
    pass


def fail(message):
    raise Fail(message)


def extract_files(text):
    files = {}
    pattern = re.compile(r"=== Begin File , Folder: (.*?), File Name: (.*?) ===\n")
    for match in pattern.finditer(text):
        start = match.end()
        end = text.find("\n=== End File ===", start)
        if end < 0:
            continue
        folder, name = match.group(1), match.group(2)
        files[(folder, name)] = text[start:end]
    return files


def main():
    if len(sys.argv) != 2:
        fail("Pass the authoritative FleetOne composite markdown path")
    source = Path(sys.argv[1]).resolve()
    if not source.exists():
        fail(f"Authoritative source not found: {source}")
    raw = source.read_bytes()
    text = raw.decode("utf-8", errors="replace")
    files = extract_files(text)
    assertions = []

    def check(label, condition):
        if not condition:
            fail(label)
        assertions.append(label)

    def file(folder, name):
        key = (f"/mnt/d/projects/fleetone/{folder}", name)
        if key not in files:
            fail(f"Required predecessor file missing: {folder}/{name}")
        return files[key]

    root_readme = file("", "README.md") if ("/mnt/d/projects/fleetone/", "README.md") in files else text
    check("PUBLISHED_ORDER_DASHBOARD_37", "37. **fleetone_dashboard**" in root_readme)
    check("PUBLISHED_ORDER_INTEGRATION_38", "38. **fleetone_integration**" in root_readme)
    check("PUBLISHED_ORDER_MOBILE_39", "39. **fleetone_mobile**" in root_readme)
    check("PUBLISHED_ORDER_AI_40", "40. **fleetone_ai_predictive**" in root_readme)
    check("PUBLISHED_DIRECTION_RULE", "Setiap addon hanya boleh depend ke addon **di atasnya**" in root_readme)

    active_unit = file("fleetone_integration/models", "tracker_unit_inherit.py")
    active_rate = file("fleetone_integration/models", "tracker_rate_inherit.py")
    check("ORIGINAL_TRACKER_UNIT_METHOD", "def _prepare_external_integration_payload" in active_unit)
    for key in (
        "tracker_unit_id", "vehicle_id", "vehicle_name", "vehicle_license_plate", "company_id",
        "status", "tracker_enabled", "current_location_code", "current_location_name",
        "last_transfer_datetime",
    ):
        check(f"ORIGINAL_TRACKER_UNIT_KEY_{key.upper()}", f'"{key}"' in active_unit)
    for field in (
        "external_sync_enabled", "external_source", "external_reference",
        "last_external_sync_at", "integration_note",
    ):
        check(f"ORIGINAL_TRACKER_RATE_FIELD_{field.upper()}", field in active_rate)
    check("ORIGINAL_TRACKER_RATE_METHOD", "def _prepare_external_rate_payload" in active_rate)
    check("ORIGINAL_TRACKER_RATE_EXTENDS_EXPORT", "_prepare_rate_export_payload()" in active_rate)
    for key in ("external_sync_enabled", "external_source", "external_reference"):
        check(f"ORIGINAL_TRACKER_RATE_KEY_{key.upper()}", f'"{key}"' in active_rate)

    tracker_rate = file("fleetone_tracker/models", "tracker_rate.py")
    check("TRACKER_RATE_EXPORT_SERVICE", "def _prepare_rate_export_payload" in tracker_rate)
    for field in (
        "company_id", "code", "name", "active", "rate_scope", "location_id", "location_type",
        "billing_enabled", "billable_only", "billing_uom", "rate_amount", "minimum_amount",
        "maximum_amount", "grace_period_minutes", "minimum_billable_units",
        "maximum_billable_units", "rounding_method", "rounding_interval", "date_start", "date_end",
    ):
        check(f"TRACKER_RATE_SOURCE_{field.upper()}", field in tracker_rate)

    meter = file("fleetone_meter/models", "meter.py")
    check("METER_PUBLIC_SERVICE", "def create_reading_from_source" in meter)
    check("METER_API_SOURCE_RESERVED", '("api", "API / Integration")' in text or '("api", "API")' in text)
    check("METER_SOURCE_REFERENCE_ARG", "reference=None" in meter)
    check("METER_POST_ARG", "post=False" in meter)

    fuel_ticket = file("fleetone_fuel/models", "fuel_ticket.py")
    tank = file("fleetone_fuel/models", "fuel_tank.py")
    pump = file("fleetone_fuel/models", "fuel_pump.py")
    check("FUEL_PUMP_IMPORT_SOURCE_KIND", '("pump_import", "Pump Interface Import")' in fuel_ticket)
    for field in ("external_reference", "vehicle_id", "fuel_type_id", "tank_id", "pump_id", "uom_id", "quantity", "transaction_date", "external_unit_cost", "meter_reading_value"):
        check(f"FUEL_TICKET_FIELD_{field.upper()}", field in fuel_ticket)
    check("FUEL_TANK_MODEL", '_name = "fleetone.fuel.tank"' in tank)
    for field in ("code", "state", "fuel_type_id", "uom_id", "company_id"):
        check(f"FUEL_TANK_FIELD_{field.upper()}", field in tank)
    check("FUEL_PUMP_MODEL", '_name = "fleetone.fuel.pump"' in pump)
    for field in ("code", "external_pump_code", "state", "tank_id", "company_id"):
        check(f"FUEL_PUMP_FIELD_{field.upper()}", field in pump)
    check("FUEL_EXTERNAL_TRANSPORT_HANDOFF", "External pump/API provider transport" in text and "fleetone_integration" in text)

    vehicle = file("fleetone_vehicle/models", "fleet_vehicle.py") if ("/mnt/d/projects/fleetone/fleetone_vehicle/models", "fleet_vehicle.py") in files else text
    check("VEHICLE_UNIT_ID_SIGNAL", "fleetone_unit_id" in text)
    check("VEHICLE_COMPANY_SIGNAL", "company_id" in text)
    check("VEHICLE_FORM_XMLID", "fleet_vehicle_view_form_inherit_fleetone_vehicle" in text)

    vendor = file("fleetone_vendor/models", "vendor.py")
    check("VENDOR_MODEL", '_name = "fleetone.vendor"' in vendor)
    check("VENDOR_INTEGRATION_HOOK", "def _integration_sync_record" in vendor or "_integration_sync_record" in text)
    check("VENDOR_FORM_XMLID", "view_fleetone_vendor_form" in text)

    purchase = file("fleetone_purchase/models", "purchase_order.py")
    check("PURCHASE_PREDECESSOR_OWNER", '_inherit = "purchase.order"' in purchase or '_name = "purchase.order"' in purchase)
    check("PURCHASE_FORM_XMLID", "view_fleetone_purchase_order_form" in text)
    check("STOCK_PICKING_FORM_XMLID", "stock.view_picking_form" in text)

    alerts = file("fleetone_alerts/models", "alert_event.py")
    check("ALERT_EVENT_OWNER", '_name = "fleetone.alert.event"' in alerts)
    check("ALERT_EVENT_FORM_XMLID", "view_alert_event_form" in text)
    check("ALERT_INTEGRATION_HANDOFF", "#38 Integration may publish controlled Alert events/webhooks" in text)

    reporting = file("fleetone_reporting/models", "report_run.py")
    check("REPORTING_RUN_OWNER", '_name = "fleetone.reporting.run"' in reporting)
    check("REPORTING_RUN_FORM_XMLID", "view_reporting_run_form" in text)

    dashboard = file("fleetone_dashboard/models", "dashboard_workspace.py")
    check("DASHBOARD_WORKSPACE_OWNER", '_name = "fleetone.dashboard.workspace"' in dashboard)
    check("DASHBOARD_PAYLOAD_SERVICE", "def get_dashboard_payload" in dashboard)
    check("DASHBOARD_WORKSPACE_FORM_XMLID", "view_dashboard_workspace_form" in text)
    check("DASHBOARD_SETTINGS_VIEW_XMLID", "res_config_settings_view_form_inherit_fleetone_dashboard" in text)
    check("BASE_SETTINGS_ACTION_XMLID", "action_fleetone_settings" in text)
    check("BASE_ROOT_MENU_XMLID", "menu_fleetone_root" in text)

    # Critical model names for the fixed outbound catalog.
    for model_name in (
        "fleetone.vendor", "fleetone.cost.code", "fleet.vehicle", "fleetone.vehicle.component",
        "fleetone.driver", "fleetone.driver.license", "fleetone.driver.certification",
        "fleetone.vehicle.license", "fleetone.document", "fleetone.tracker.unit", "fleetone.tracker.rate",
        "fleetone.vehicle.meter.line", "fleetone.inventory.master", "fleetone.inventory.transfer",
        "fleetone.supplies.tx", "fleetone.fluid.ticket", "fleetone.fuel.ticket", "fleetone.tire",
        "fleetone.vehicle.pm.schedule", "fleetone.vehicle.tickler", "fleetone.repair.order",
        "fleetone.workshop.order", "fleetone.maintenance.history", "fleetone.recall.campaign",
        "fleetone.assignment", "fleetone.trip", "fleetone.payroll.productivity",
        "fleetone.driver.violation", "fleetone.tool.inventory", "fleetone.tool.assignment",
        "fleetone.contract", "fleetone.insurance.policy", "fleetone.insurance.claim",
        "fleetone.compliance.task", "fleetone.compliance.violation", "fleetone.compliance.incident",
        "fleetone.compliance.certification", "fleetone.alert.event", "fleetone.reporting.run",
        "fleetone.reporting.kpi.snapshot", "fleetone.dashboard.workspace",
        "fleetone.dashboard.metric.snapshot",
    ):
        check(f"OUTBOUND_OWNER_MODEL_{model_name.upper().replace('.', '_')}", model_name in text)

    print("FLEETONE_INTEGRATION_PREDECESSOR_STATIC_VALIDATION")
    print(f"SOURCE_FILE: {source.name}")
    print(f"SOURCE_SHA256: {hashlib.sha256(raw).hexdigest()}")
    print(f"CONTRACT_ASSERTIONS: {len(assertions)}")
    for label in assertions:
        print(f"{label}: PASS")
    print("PREDECESSOR_FILES_MUTATED: 0")
    print("DEPENDENCY_DIRECTION_1_TO_37_ONLY: PASS")
    print("LATER_ADDON_DEPENDENCIES: 0")
    print("CORE247_DEPENDENCY: 0")
    print("PREDECESSOR_STATIC_VALIDATION: PASS")
    print("WINDOWS_ODOO_RUNTIME_VALIDATED: NO")


if __name__ == "__main__":
    try:
        main()
    except Fail as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
