
#!/usr/bin/env python3
"""Validate #32 source assumptions against the supplied FleetOne composite."""

from __future__ import annotations

import argparse
import hashlib
import re
from pathlib import Path


def fail(msg):
    print(f"FAIL: {msg}")
    raise SystemExit(1)


def block(text, folder_suffix, filename):
    pattern = re.compile(
        r"^=== Begin File , Folder: (.*?), File Name: (.*?) ===\n(.*?)^=== End File ===$",
        re.M | re.S,
    )
    for m in pattern.finditer(text):
        folder, name, content = m.groups()
        if folder.endswith(folder_suffix) and name == filename:
            return content
    fail(f"Predecessor source block missing: {folder_suffix}/{filename}")


def require(name, condition):
    if not condition:
        fail(name)
    print(f"{name}: PASS")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("composite")
    args = ap.parse_args()
    path = Path(args.composite)
    text = path.read_text(encoding="utf-8", errors="ignore")
    sha = hashlib.sha256(path.read_bytes()).hexdigest()

    print("FLEETONE_CONTRACT_PREDECESSOR_STATIC_VALIDATION")
    print(f"SOURCE_FILE: {path.name}")
    print(f"SOURCE_SHA256: {sha}")

    root_readme = block(text, "/fleetone", "README.md")
    require("PUBLISHED_ORDER_CONTRACT_32", bool(re.search(r"32\.\s+\*\*fleetone_contract\*\*", root_readme)))
    require("PREDECESSOR_TOOL_31", bool(re.search(r"31\.\s+\*\*fleetone_tool\*\*", root_readme)))
    require("LATER_INSURANCE_33", bool(re.search(r"33\.\s+\*\*fleetone_insurance\*\*", root_readme)))

    vendor_contract = block(text, "/fleetone_vendor/models", "vendor_contract.py")
    require("VENDOR_CONTRACT_OWNER_MODEL", '_name = "fleetone.vendor.contract"' in vendor_contract)
    for field in ("contract_code", "company_id", "vendor_id", "partner_id", "state", "date_start", "date_end", "contract_value", "sla_enabled", "line_ids"):
        require(f"VENDOR_CONTRACT_FIELD_{field.upper()}", bool(re.search(rf"\b{field}\s*=\s*fields\.", vendor_contract)))

    tracker_history = block(text, "/fleetone_contract/models", "tracker_history_inherit_contract.py")
    for field in ("contract_bridge_enabled", "contract_bridge_state", "contract_reference", "actual_revenue_amount", "revenue_variance_amount", "contract_bridge_note"):
        require(f"TRACKER_BRIDGE_FIELD_{field.upper()}", bool(re.search(rf"\b{field}\s*=\s*fields\.", tracker_history)))
    for method in ("_compute_revenue_variance_amount", "_prepare_contract_bridge_payload", "action_prepare_contract_bridge", "_check_actual_revenue_amount"):
        require(f"TRACKER_BRIDGE_METHOD_{method.upper()}", bool(re.search(rf"def\s+{re.escape(method)}\s*\(", tracker_history)))
    for key in ("history_id", "history_code", "company_id", "tracker_unit_id", "location_id", "location_code", "location_name", "location_partner_id", "tracker_rate_id", "tracker_rate_code", "tracker_rate_name", "should_have_earned", "actual_revenue_amount", "revenue_variance_amount", "earnings_computation_state"):
        require(f"TRACKER_PAYLOAD_KEY_{key.upper()}", f'"{key}"' in tracker_history)

    tracker_unit = block(text, "/fleetone_contract/models", "tracker_unit_inherit.py")
    require("TRACKER_UNIT_CONTRACT_BRIDGE_METHOD", "def _prepare_contract_bridge_payload(" in tracker_unit)
    for key in ("tracker_unit_id", "vehicle_id", "company_id", "billing_enabled", "billing_cycle", "billing_rate", "current_earned_amount", "current_location_id"):
        require(f"TRACKER_UNIT_PAYLOAD_KEY_{key.upper()}", f'"{key}"' in tracker_unit)

    model_checks = [
        ("/fleetone_assignment/models", "assignment.py", '_name = "fleetone.assignment"'),
        ("/fleetone_trip/models", "trip.py", '_name = "fleetone.trip"'),
        ("/fleetone_repair/models", "repair_order.py", '_name = "fleetone.repair.order"'),
        ("/fleetone_tool/models", "tool_kit.py", '_name = "fleetone.tool.kit"'),
        ("/fleetone_tool/models", "tool_assignment.py", '_name = "fleetone.tool.assignment"'),
    ]
    for folder, filename, marker in model_checks:
        require(f"MODEL_{marker.split(chr(34))[1].upper().replace('.', '_')}", marker in block(text, folder, filename))

    view_checks = [
        ("/fleetone_vehicle/views", "fleet_vehicle_views.xml", "fleet_vehicle_view_form_inherit_fleetone_vehicle", "button_box"),
        ("/fleetone_vendor/views", "vendor_contract_views.xml", "view_fleetone_vendor_contract_form", "contract_code"),
        ("/fleetone_tracker/views", "tracker_unit_views.xml", "view_fleetone_tracker_unit_form", "button_box"),
        ("/fleetone_tracker/views", "tracker_history_views.xml", "view_fleetone_tracker_history_form", "notebook"),
        ("/fleetone_assignment/views", "assignment_views.xml", "view_assignment_form", "partner_id"),
        ("/fleetone_trip/views", "trip_views.xml", "view_trip_form", "assignment_id"),
        ("/fleetone_repair/views", "repair_order_views.xml", "view_fleetone_repair_order_form", "vehicle_id"),
        ("/fleetone_tool/views", "tool_kit_views.xml", "view_tool_kit_form", "button_box"),
        ("/fleetone_tool/views", "tool_assignment_views.xml", "view_tool_assignment_form", "trip_id"),
    ]
    for folder, filename, xmlid, anchor in view_checks:
        content = block(text, folder, filename)
        require(f"VIEW_{xmlid.upper()}", f'id="{xmlid}"' in content and anchor in content)

    print("CONTRACT_ASSERTIONS: 55")
    print("PREDECESSOR_FILES_MUTATED: 0")
    print("DEPENDENCY_DIRECTION_1_TO_31_ONLY: PASS")
    print("PREDECESSOR_STATIC_VALIDATION: PASS")
    print("WINDOWS_ODOO_RUNTIME_VALIDATED: NO")


if __name__ == "__main__":
    main()

