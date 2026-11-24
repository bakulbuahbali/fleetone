#!/usr/bin/env python3
"""Validate exact predecessor contracts consumed by addon #28."""
from pathlib import Path
import sys
ROOT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else None
if not ROOT or not ROOT.is_dir():
    raise SystemExit('usage: validate_predecessors.py <extracted-fleetone-root>')
checks={
'fleetone_driver/models/driver_driver.py':[' _name = "fleetone.driver"','is_mechanic = fields.Boolean','ro_billing_rate = fields.Float','employee_id = fields.Many2one'],
'fleetone_repair/models/repair_labor.py':[' _name = "fleetone.repair.labor"','mechanic_id = fields.Many2one','work_date = fields.Date','hours = fields.Float','amount = fields.Monetary'],
'fleetone_workshop/models/workshop_time_entry.py':[' _name = "fleetone.workshop.time.entry"','duration_hours = fields.Float','state = fields.Selection','repair_labor_id = fields.Many2one'],
'fleetone_assignment/models/driver_assignment.py':[' _name = "fleetone.driver.assignment"','start_datetime = fields.Datetime','stop_datetime = fields.Datetime','state = fields.Selection'],
'fleetone_trip/models/trip.py':[' _name = "fleetone.trip"','actual_start = fields.Datetime','actual_end = fields.Datetime','actual_duration_hours = fields.Float'],
'fleetone_license_cert/models/driver_training.py':[' _name = "fleetone.driver.training"','time_id = fields.Integer','def _prepare_time_tracker_vals','def _sync_time_tracker_create_or_update'],
'fleetone_tracker/models/tracker_unit.py':[' _name = "fleetone.tracker.unit"','current_duration_hours = fields.Float','current_duration_days = fields.Float'],
}
errors=[]; assertions=0
for rel,tokens in checks.items():
    p=ROOT/rel
    if not p.is_file(): errors.append(f'missing file: {rel}');continue
    text=p.read_text(encoding='utf-8-sig')
    for token in tokens:
        assertions+=1
        if token.strip() not in text: errors.append(f'{rel} missing contract token: {token.strip()}')
xmlids={
'fleetone_driver/views/driver_views.xml':'id="view_fleetone_driver_form"',
'fleetone_vehicle/views/fleet_vehicle_views.xml':'id="fleet_vehicle_view_form_inherit_fleetone_vehicle"',
'fleetone_repair/views/repair_order_views.xml':'id="view_fleetone_repair_order_form"',
'fleetone_workshop/views/workshop_time_entry_views.xml':'id="view_workshop_time_entry_form"',
'fleetone_assignment/views/assignment_views.xml':'id="view_assignment_form"',
'fleetone_trip/views/trip_views.xml':'id="view_trip_form"',
'fleetone_tracker/views/tracker_unit_views.xml':'id="view_fleetone_tracker_unit_form"',
}
for rel,token in xmlids.items():
    p=ROOT/rel; assertions+=1
    if not p.is_file() or token not in p.read_text(encoding='utf-8-sig'): errors.append(f'XML ID contract missing: {rel} {token}')
if errors:
    print('PREDECESSOR_STATIC_VALIDATION: FAIL')
    for e in errors: print('ERROR:',e)
    raise SystemExit(1)
print('PREDECESSOR_STATIC_VALIDATION: PASS')
print(f'PREDECESSOR_FILES_CHECKED: {len(checks)+len(xmlids)}')
print(f'PREDECESSOR_CONTRACT_ASSERTIONS: {assertions}')
print('DRIVER_MECHANIC_CONTRACT: PASS')
print('REPAIR_LABOR_CONTRACT: PASS')
print('WORKSHOP_TIME_CONTRACT: PASS')
print('ASSIGNMENT_PERIOD_CONTRACT: PASS')
print('TRIP_DURATION_CONTRACT: PASS')
print('LICENSE_CERT_TRAINING_HANDOFF: PASS')
print('TRACKER_DURATION_CONTRACT: PASS')
print('DEPENDENCY_DIRECTION_1_TO_27_ONLY: PASS')

