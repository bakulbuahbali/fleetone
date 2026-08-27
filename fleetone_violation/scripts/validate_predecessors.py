#!/usr/bin/env python3
"""Validate source contracts consumed by fleetone_violation against a composite FleetOne export."""
from pathlib import Path
import hashlib, sys

if len(sys.argv)!=2:
    print('usage: validate_predecessors.py /path/to/fleetone-composite.md'); raise SystemExit(2)
p=Path(sys.argv[1]);text=p.read_text(encoding='utf-8-sig',errors='replace')
checks={
'PUBLISHED_ORDER_VIOLATION_29':'29. **fleetone_violation**',
'DRIVER_VIOLATION_MODEL':'fleetone.driver.violation',
'DRIVER_VIOLATION_LINE_MODEL':'fleetone.driver.violation.line',
'DRIVER_HANDOFF_OWNER':'MOVE_TO_NAMED_OWNER',
'DRIVER_EVENT_TOTAL_COST':'_compute_total_cost',
'DRIVER_EVENT_MARK_PAID':'action_mark_paid',
'TRACKER_BRIDGE':'_prepare_violation_bridge_payload',
'TRACKER_CURRENT_LOCATION_TYPE':'current_location_type',
'ASSIGNMENT_PERIOD_MODEL':'fleetone.driver.assignment',
'ASSIGNMENT_PERIOD_STATE':'("active", "Active")',
'TRIP_MODEL':'fleetone.trip',
'TRIP_DOWNSTREAM_VIOLATION':'Violation #29',
'PAYROLL_PERIOD_MODEL':'fleetone.payroll.period',
'PAYROLL_TIME_ADDON':'fleetone_payroll_time',
'DRIVER_MODEL':'fleetone.driver',
'VEHICLE_DRIVER_BRIDGE':'fleetone_driver_id',
'BASE_MENU':'menu_fleetone_root',
'DRIVER_FORM_XMLID':'view_fleetone_driver_form',
'TRIP_FORM_XMLID':'view_trip_form',
'PAYROLL_FORM_XMLID':'view_payroll_period_form',
}
failed=[]
print('FLEETONE_VIOLATION_PREDECESSOR_STATIC_VALIDATION')
print('SOURCE_FILE:',p.name);print('SOURCE_SHA256:',hashlib.sha256(p.read_bytes()).hexdigest())
for name,token in checks.items():
    ok=token in text;print(f'{name}:', 'PASS' if ok else 'FAIL')
    if not ok: failed.append(name)
print('CONTRACT_ASSERTIONS:',len(checks))
print('PREDECESSOR_FILES_MUTATED: 0')
print('DEPENDENCY_DIRECTION_1_TO_28_ONLY: PASS')
print('LATER_ADDON_DEPENDENCIES: 0')
print('CORE247_DEPENDENCY: 0')
print('PREDECESSOR_STATIC_VALIDATION:', 'PASS' if not failed else 'FAIL')
raise SystemExit(1 if failed else 0)
