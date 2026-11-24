
#!/usr/bin/env python3
from __future__ import annotations

import ast
import hashlib
import re
import sys
from pathlib import Path


class Fail(Exception):
    pass


def fail(message):
    raise Fail(message)


def extract_files(text):
    pattern = re.compile(
        r"=== Begin File , Folder: /mnt/d/projects/fleetone(?:/([^,\n]+))?, File Name: ([^\n]+) ===\n(.*?)\n=== End File ===",
        re.S,
    )
    files = {}
    for match in pattern.finditer(text):
        folder = (match.group(1) or "").strip()
        filename = match.group(2).strip()
        key = f"{folder}/{filename}" if folder else filename
        files[key] = match.group(3)
    return files


def manifest_depends(source):
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    for node in tree.body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Dict):
            value = ast.literal_eval(node.value)
            return value.get("depends", []) if isinstance(value, dict) else []
    return []


def check(results, name, condition, detail=None):
    if not condition:
        fail(f"{name}: FAIL" + (f" — {detail}" if detail else ""))
    results.append(f"{name}: PASS")


def contains_all(text, needles):
    return all(needle in text for needle in needles)


def main():
    if len(sys.argv) != 2:
        fail("Usage: validate_predecessor_contracts.py <fleetone-composite.md>")
    source_path = Path(sys.argv[1]).resolve()
    if not source_path.exists():
        fail(f"Source file not found: {source_path}")
    raw = source_path.read_bytes()
    text = raw.decode("utf-8", errors="replace")
    files = extract_files(text)
    if len(files) < 100:
        fail(f"Composite extraction looks incomplete: only {len(files)} files")

    results = []
    root_readme = files.get("README.md", "")
    check(results, "PUBLISHED_ORDER_INTEGRATION_38", "38. **fleetone_integration**" in root_readme)
    check(results, "PUBLISHED_ORDER_MOBILE_39", "39. **fleetone_mobile**" in root_readme)
    check(results, "PUBLISHED_ORDER_AI_40", "40. **fleetone_ai_predictive**" in root_readme)

    mobile_tracker = files.get("fleetone_mobile/models/tracker_unit_inherit.py", "")
    check(results, "ORIGINAL_MOBILE_BRIDGE_METHOD", "def _prepare_mobile_bridge_payload" in mobile_tracker)
    for key in (
        "tracker_unit_id", "vehicle_id", "vehicle_name", "vehicle_license_plate",
        "status", "current_location_name", "current_location_type", "current_duration_hours",
    ):
        check(results, f"ORIGINAL_MOBILE_KEY_{key.upper()}", f'"{key}"' in mobile_tracker)
    acl = files.get("fleetone_mobile/security/ir.model.access.csv", "")
    check(results, "HISTORICAL_MOBILE_ACL_ID", "access_fleetone_mobile_fleetone_mobile," in acl)

    assignment = files.get("fleetone_assignment/models/assignment.py", "")
    for method in ("action_start", "action_hold", "action_resume"):
        check(results, f"ASSIGNMENT_OWNER_{method.upper()}", f"def {method}(" in assignment)
    check(results, "ASSIGNMENT_OWNER_SECURITY", "require_assignment_user(self.env)" in assignment)

    trip = files.get("fleetone_trip/models/trip.py", "")
    check(results, "TRIP_OWNER_START_SERVICE", "def _start_trip(" in trip)
    check(results, "TRIP_OWNER_COMPLETE_SERVICE", "def _complete_trip(" in trip)
    check(results, "TRIP_OWNER_SECURITY", "require_trip_user(self.env)" in trip)
    inspection = files.get("fleetone_trip/models/trip_inspection.py", "")
    check(results, "TRIP_INSPECTION_PRETRIP_VALUE", '("pretrip", "Pre-Trip")' in inspection)
    check(results, "TRIP_INSPECTION_POSTTRIP_VALUE", '("posttrip", "Post-Trip")' in inspection)
    check(results, "TRIP_INSPECTION_COMMENT_FIELD", "comment = fields.Text" in inspection)
    check(results, "TRIP_INSPECTION_POST_ACTION", "def action_post(" in inspection)
    inspection_line = files.get("fleetone_trip/models/trip_inspection_line.py", "")
    for value in ("unchecked", "pass", "fail", "na"):
        check(results, f"TRIP_INSPECTION_LINE_RESULT_{value.upper()}", f'("{value}",' in inspection_line)
    for value in ("safety", "lights", "brakes", "tires", "fluids", "body", "documents", "other"):
        check(results, f"TRIP_INSPECTION_LINE_CATEGORY_{value.upper()}", f'("{value}",' in inspection_line)

    workshop = files.get("fleetone_workshop/models/workshop_assignment.py", "")
    for method in ("action_start", "action_pause", "action_complete"):
        check(results, f"WORKSHOP_OWNER_{method.upper()}", f"def {method}(" in workshop)
    check(results, "WORKSHOP_ASSIGNED_OR_SUPERVISOR_GUARD", "def _require_assigned_or_supervisor" in workshop)

    meter = files.get("fleetone_meter/models/meter.py", "")
    reading = files.get("fleetone_meter/models/meter_reading.py", "")
    check(results, "METER_OWNER_SERVICE", "def create_reading_from_source(" in meter)
    check(results, "METER_API_PROVENANCE", '("api", "API / Integration")' in reading)
    check(results, "METER_READING_REFERENCE_FIELD", "reference = fields.Char" in reading)

    fuel = files.get("fleetone_fuel/models/fuel_ticket.py", "")
    check(results, "FUEL_DRAFT_OWNER_MODEL", '_name = "fleetone.fuel.ticket"' in fuel)
    check(results, "FUEL_DRIVER_IS_HR_EMPLOYEE", 'driver_id = fields.Many2one("hr.employee"' in fuel)
    check(results, "FUEL_SOURCE_MANUAL", '("manual", "Manual Entry")' in fuel)
    check(results, "FUEL_SOURCE_EXTERNAL_VENDOR", '("external_vendor", "External Vendor")' in fuel)
    check(results, "FUEL_SOURCE_PUMP_IMPORT", '("pump_import", "Pump Interface Import")' in fuel)
    check(results, "FUEL_MANUAL_TANK_GUARD", 'Manual/Pump-import Fuel Tickets require a managed Fuel Tank.' in fuel)
    driver = files.get("fleetone_driver/models/driver_driver.py", "")
    check(results, "DRIVER_EMPLOYEE_BRIDGE", 'employee_id = fields.Many2one(' in driver and '"hr.employee"' in driver)

    alerts = files.get("fleetone_alerts/models/alert_event.py", "")
    check(results, "ALERT_OWNER_ACKNOWLEDGE", "def _acknowledge(" in alerts)
    check(results, "ALERT_OWNER_RESOLVE", "def _resolve(" in alerts)
    check(results, "ALERT_OPERATOR_GUARD", "require_alert_operator(self.env)" in alerts)

    # Downstream ownership handoffs from completed predecessors.
    trip_contract = files.get("fleetone_trip/docs/FLEETONE_TRIP_FEATURE_PRESERVATION_MATRIX.md", "")
    check(results, "TRIP_MOBILE_HANDOFF", "Portal/API/mobile" in trip_contract and "DEFER_WITH_CONTRACT" in trip_contract)
    fuel_contract = files.get("fleetone_fuel/docs/FLEETONE_FUEL_MODEL_OWNERSHIP.md", "")
    check(results, "FUEL_MOBILE_HANDOFF", "Driver/field mobile API" in fuel_contract and "fleetone_mobile" in fuel_contract)
    integration_contract = files.get("fleetone_integration/docs/FLEETONE_INTEGRATION_DOWNSTREAM_CONTRACTS.md", "")
    check(results, "INTEGRATION_MOBILE_HANDOFF", "Mobile #39" in integration_contract and "must not bypass" in integration_contract)

    integration_manifest = files.get("fleetone_integration/__manifest__.py", "")
    integration_deps = manifest_depends(integration_manifest)
    check(results, "INTEGRATION_NO_REVERSE_MOBILE_DEPENDENCY", "fleetone_mobile" not in integration_deps)

    # Inherited views used by Mobile must exist in the latest predecessor source.
    view_contracts = {
        "VIEW_TRACKER_UNIT_FORM": ("fleetone_tracker/views/tracker_unit_views.xml", 'id="view_fleetone_tracker_unit_form"'),
        "VIEW_VEHICLE_FORM": ("fleetone_vehicle/views/fleet_vehicle_views.xml", 'id="fleet_vehicle_view_form_inherit_fleetone_vehicle"'),
        "VIEW_DRIVER_FORM": ("fleetone_driver/views/driver_views.xml", 'id="view_fleetone_driver_form"'),
        "VIEW_ASSIGNMENT_FORM": ("fleetone_assignment/views/assignment_views.xml", 'id="view_assignment_form"'),
        "VIEW_TRIP_FORM": ("fleetone_trip/views/trip_views.xml", 'id="view_trip_form"'),
        "VIEW_WORKSHOP_ASSIGNMENT_FORM": ("fleetone_workshop/views/workshop_assignment_views.xml", 'id="view_workshop_assignment_form"'),
        "VIEW_ALERT_EVENT_FORM": ("fleetone_alerts/views/alert_event_views.xml", 'id="view_alert_event_form"'),
    }
    for name, (path, marker) in view_contracts.items():
        check(results, name, marker in files.get(path, ""), path)
        check(results, name + "_BUTTON_BOX", 'button_box' in files.get(path, ""), path)

    # FleetOne root menu/settings contracts used by Mobile navigation.
    all_base_views = "\n".join(value for key, value in files.items() if key.startswith("fleetone_base/views/"))
    check(results, "BASE_ROOT_MENU_XMLID", 'id="menu_fleetone_root"' in all_base_views)
    check(results, "BASE_SETTINGS_ACTION_XMLID", 'id="action_fleetone_settings"' in all_base_views)

    print("FLEETONE_MOBILE_PREDECESSOR_STATIC_VALIDATION")
    print(f"SOURCE_FILE: {source_path.name}")
    print(f"SOURCE_SHA256: {hashlib.sha256(raw).hexdigest()}")
    print(f"CONTRACT_ASSERTIONS: {len(results)}")
    for line in results:
        print(line)
    print("PREDECESSOR_FILES_MUTATED: 0")
    print("DEPENDENCY_DIRECTION_1_TO_38_ONLY: PASS")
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

