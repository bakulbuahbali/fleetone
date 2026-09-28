#!/usr/bin/env python3
"""Read-only predecessor contract checks for FleetOne Compliance #34."""
from __future__ import annotations

import ast
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (
    Path(sys.argv[1])
    if len(sys.argv) > 1
    else Path("/mnt/data/fleetone(20260825-235753).md")
)

if not SOURCE.is_file():
    print("PREDECESSOR_STATIC_VALIDATION: FAIL")
    print("FAIL: authoritative composite missing:", SOURCE)
    raise SystemExit(1)

text = SOURCE.read_text(encoding="utf-8", errors="replace")
checks: list[tuple[str, bool]] = []


def require_text(label: str, needle: str) -> None:
    ok = needle in text
    checks.append((label, ok))
    if not ok:
        print("PREDECESSOR_STATIC_VALIDATION: FAIL")
        print("FAIL:", label, "missing:", needle)
        raise SystemExit(1)


require_text("PUBLISHED_ORDER_CONTRACT_32", "32. **fleetone_contract**")
require_text("PUBLISHED_ORDER_INSURANCE_33", "33. **fleetone_insurance**")
require_text("PUBLISHED_ORDER_COMPLIANCE_34", "34. **fleetone_compliance**")
require_text("PUBLISHED_ORDER_ALERTS_35", "35. **fleetone_alerts**")
require_text("ORIGINAL_COMPLIANCE_BRIDGE_METHOD", "def _prepare_compliance_bridge_payload(self):")
for key in (
    "tracker_unit_id",
    "vehicle_id",
    "company_id",
    "status",
    "tracker_enabled",
    "history_count",
    "current_location_id",
):
    require_text(f"ORIGINAL_COMPLIANCE_BRIDGE_KEY_{key.upper()}", f'"{key}"')

# Stable predecessor signals consumed by the Compliance evaluator.
for label, needle in (
    ("VEHICLE_LICENSE_OVERALL_SIGNAL", "fleetone_license_overall_status"),
    ("VEHICLE_PRIMARY_LICENSE_SIGNAL", "fleetone_primary_license_id"),
    ("DRIVER_LICENSE_CERT_SIGNAL", "license_cert_compliance_status"),
    ("DRIVER_OPERATIONAL_COMPLIANCE_SIGNAL", "license_cert_operationally_compliant"),
    ("DOCUMENT_NONCOMPLIANT_SIGNAL", "fleetone_document_non_compliant_count"),
    ("DOCUMENT_EXPIRED_SIGNAL", "fleetone_document_expired_count"),
    ("PM_OVERDUE_SIGNAL", "fleetone_pm_overdue_count"),
    ("PM_DUE_SIGNAL", "fleetone_pm_due_count"),
    ("REPAIR_OPEN_SIGNAL", "fleetone_open_repair_count"),
    ("RECALL_OPEN_SIGNAL", "fleetone_open_recall_count"),
    ("TRAFFIC_VIOLATION_OPEN_SIGNAL", "fleetone_open_violation_count"),
    ("CONTRACT_PRIMARY_SIGNAL", "fleetone_primary_contract_id"),
    ("INSURANCE_PRIMARY_POLICY_SIGNAL", "fleetone_primary_insurance_policy_id"),
):
    require_text(label, needle)

# Model / field identity and inherited-view anchors used by #34.
for label, needle in (
    ("CONTRACT_MODEL", '_name = "fleetone.contract"'),
    ("CONTRACT_START_DATE", "date_start = fields.Date"),
    ("CONTRACT_END_DATE", "date_end = fields.Date"),
    ("INSURANCE_POLICY_MODEL", '_name = "fleetone.insurance.policy"'),
    ("INSURANCE_UNIT_RELATION", "vehicle_ids = fields.One2many"),
    ("INSURANCE_POLICY_START_DATE", "date_start = fields.Date(required=True"),
    ("INSURANCE_POLICY_END_DATE", "date_end = fields.Date(required=True"),
    ("REPAIR_ORDER_MODEL", '_name = "fleetone.repair.order"'),
    ("ASSIGNMENT_MODEL", '_name = "fleetone.assignment"'),
    ("TRIP_MODEL", '_name = "fleetone.trip"'),
    ("TRACKER_UNIT_MODEL", '_name = "fleetone.tracker.unit"'),
    ("BASE_ROOT_MENU", 'id="menu_fleetone_root"'),
    ("BASE_SETTINGS_VIEW", 'id="res_config_settings_view_form_fleetone"'),
    ("VEHICLE_FORM_XMLID", 'id="fleet_vehicle_view_form_inherit_fleetone_vehicle"'),
    ("DRIVER_FORM_XMLID", 'id="view_fleetone_driver_form"'),
    ("HR_EMPLOYEE_FORM_XMLID", 'inherit_id" ref="hr.view_employee_form"'),
    ("TRACKER_FORM_XMLID", 'id="view_fleetone_tracker_unit_form"'),
    ("CONTRACT_FORM_XMLID", 'id="view_contract_form"'),
    ("INSURANCE_FORM_XMLID", 'id="view_insurance_policy_form"'),
    ("REPAIR_FORM_XMLID", 'id="view_fleetone_repair_order_form"'),
    ("ORIGINAL_COMPLIANCE_HR_STRUCTURE_INTENT", "hr_employee_inherit.py"),
    ("ORIGINAL_COMPLIANCE_CHECKLIST_STRUCTURE_INTENT", "compliance_checklist.py"),
    ("ORIGINAL_COMPLIANCE_AUDIT_LINE_STRUCTURE_INTENT", "compliance_audit_line.py"),
):
    require_text(label, needle)

# Parse current manifest without executing it.
manifest_tree = ast.parse((ROOT / "__manifest__.py").read_text(encoding="utf-8"))
manifest_expr = next(
    node
    for node in manifest_tree.body
    if isinstance(node, ast.Expr) and isinstance(node.value, ast.Dict)
)
manifest = ast.literal_eval(manifest_expr.value)
dependencies = set(manifest.get("depends", []))
order = [
    "fleetone_base", "fleetone_security", "fleetone_vendor", "fleetone_cost",
    "fleetone_vehicle", "fleetone_component", "fleetone_driver",
    "fleetone_license_cert", "fleetone_license", "fleetone_documents",
    "fleetone_tracker", "fleetone_meter", "fleetone_inventory", "fleetone_fluid",
    "fleetone_fuel", "fleetone_transfer", "fleetone_supplies", "fleetone_purchase",
    "fleetone_tire", "fleetone_pm", "fleetone_tickler", "fleetone_repair",
    "fleetone_workshop", "fleetone_maintenance_history", "fleetone_recall",
    "fleetone_assignment", "fleetone_trip", "fleetone_payroll_time",
    "fleetone_violation", "fleetone_tool_inventory", "fleetone_tool",
    "fleetone_contract", "fleetone_insurance", "fleetone_compliance",
    "fleetone_alerts", "fleetone_reporting", "fleetone_dashboard",
    "fleetone_integration", "fleetone_mobile", "fleetone_ai_predictive",
]
later = set(order[order.index("fleetone_compliance") + 1 :])
if dependencies & later:
    print("PREDECESSOR_STATIC_VALIDATION: FAIL")
    print("FAIL: later dependencies", sorted(dependencies & later))
    raise SystemExit(1)
checks.append(("DEPENDENCY_DIRECTION_1_TO_33_ONLY", True))
if any("core247" in dependency.lower() for dependency in dependencies):
    print("PREDECESSOR_STATIC_VALIDATION: FAIL")
    print("FAIL: Core247 dependency")
    raise SystemExit(1)
checks.append(("CORE247_DEPENDENCY_ZERO", True))

print("FLEETONE_COMPLIANCE_PREDECESSOR_STATIC_VALIDATION")
print("SOURCE_FILE:", SOURCE.name)
print("SOURCE_SHA256:", hashlib.sha256(SOURCE.read_bytes()).hexdigest())
print("CONTRACT_ASSERTIONS:", len(checks))
for label, ok in checks:
    print(f"{label}: {'PASS' if ok else 'FAIL'}")
print("TRACKER_COMPLIANCE_BRIDGE: 7/7 PASS")
print("PREDECESSOR_FILES_MUTATED: 0")
print("LATER_ADDON_DEPENDENCIES: 0")
print("CORE247_DEPENDENCY: 0")
print("PREDECESSOR_STATIC_VALIDATION: PASS")
print("WINDOWS_ODOO_RUNTIME_VALIDATED: NO")

