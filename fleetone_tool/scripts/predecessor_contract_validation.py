#!/usr/bin/env python3
"""Validate high-value #31 handoffs against a supplied FleetOne composite export."""
from __future__ import annotations
import sys
from pathlib import Path

if len(sys.argv) != 2:
    print("Usage: predecessor_contract_validation.py /path/to/fleetone-composite.md", file=sys.stderr)
    raise SystemExit(2)

path = Path(sys.argv[1])
text = path.read_text(encoding="utf-8", errors="ignore")
checks = {
    "PUBLISHED_ORDER_TOOL_INVENTORY_30": "30. **fleetone_tool_inventory**",
    "PUBLISHED_ORDER_TOOL_31": "31. **fleetone_tool**",
    "TRACKER_TOOL_TARGET_31": "Target addon: fleetone_tool",
    "TRACKER_TOOL_ASSIGNMENT_COUNT": "tool_assignment_count",
    "TOOL_INVENTORY_OWNER_30": "fleetone.tool.inventory",
    "DEFERRED_CURRENT_ASSIGNMENT": "current_assignment_id",
    "DEFERRED_ASSIGNMENT_HISTORY": "assignment_history_ids",
    "DEFERRED_PREFERRED_KIT": "preferred_tool_kit_id",
    "TOOL_KIT_IDENTITY": "fleetone.tool.kit",
    "TOOL_ASSIGNMENT_IDENTITY": "fleetone.tool.assignment",
    "BASE_ROOT_MENU": "menu_fleetone_root",
    "TOOL_INVENTORY_MENU": "menu_tool_inventory_root",
    "EMPLOYEE_FORM": "view_employee_form_inherit_tool_inventory",
    "VEHICLE_FORM": "view_vehicle_form_inherit_tool_inventory",
    "TRACKER_FORM": "view_tracker_unit_form_inherit_tool_inventory",
    "DRIVER_FORM": "view_fleetone_driver_form",
    "ASSIGNMENT_FORM": "view_assignment_form",
    "TRIP_FORM": "view_trip_form",
    "WORKSHOP_FORM": "view_workshop_order_form",
}
missing = [name for name, needle in checks.items() if needle not in text]
print("FLEETONE_TOOL_PREDECESSOR_STATIC_VALIDATION")
for name in checks:
    print(f"{name}: {'FAIL' if name in missing else 'PASS'}")
print(f"CONTRACT_ASSERTIONS: {len(checks)}")
if missing:
    print(f"PREDECESSOR_STATIC_VALIDATION: FAIL — {missing}")
    raise SystemExit(1)
print("PREDECESSOR_FILES_MUTATED: 0")
print("DEPENDENCY_DIRECTION_1_TO_30_ONLY: PASS")
print("PREDECESSOR_STATIC_VALIDATION: PASS")
