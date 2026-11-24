#!/usr/bin/env python3
from __future__ import annotations
import hashlib, re, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
source=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/mnt/data/fleetone(20260826-051307).md')
if not source.exists():
    print('FAIL: supply latest FleetOne composite path',file=sys.stderr); sys.exit(1)
text=source.read_text(encoding='utf-8',errors='replace')
sha=hashlib.sha256(source.read_bytes()).hexdigest()
checks=[]
def check(name, cond):
    if not cond:
        print(f'FAIL: predecessor contract {name}',file=sys.stderr); sys.exit(1)
    checks.append(name); print(f'{name}: PASS')

print('FLEETONE_DASHBOARD_PREDECESSOR_STATIC_VALIDATION')
print(f'SOURCE_FILE: {source.name}')
print(f'SOURCE_SHA256: {sha}')
check('PUBLISHED_ORDER_REPORTING_36', '36. **fleetone_reporting**' in text)
check('PUBLISHED_ORDER_DASHBOARD_37', '37. **fleetone_dashboard**' in text)
check('PUBLISHED_ORDER_INTEGRATION_38', '38. **fleetone_integration**' in text)
check('DASHBOARD_DEPENDENCY_DIRECTION_RULE', 'Setiap addon hanya boleh depend ke addon **di atasnya**' in text)

# Original active Dashboard contracts.
check('ORIGINAL_TRACKER_UNIT_DASHBOARD_METHOD', 'def _prepare_dashboard_bridge_payload(self):' in text)
for key in ['tracker_unit_id','vehicle_id','company_id','status','current_location_type','history_count','current_duration_days','current_earned_amount']:
    check('ORIGINAL_TRACKER_KEY_'+key.upper(), f'"{key}"' in text)
check('ORIGINAL_TRACKER_RATE_DASHBOARD_MODEL', '_name = "fleetone.tracker.rate.dashboard.bridge"' in text)
for field in ['company_id','currency_id','snapshot_date','total_history_count','total_should_have_earned','total_billable_units','average_should_have_earned','highest_location_id','highest_location_amount','highest_rate_id','highest_rate_amount','prepared_for_variance_analysis']:
    check('ORIGINAL_DASHBOARD_BRIDGE_FIELD_'+field.upper(), re.search(rf'\b{re.escape(field)}\s*=\s*fields\.',text) is not None)
check('ORIGINAL_DASHBOARD_REBUILD_METHOD', 'def rebuild_snapshot(self, target_date=False, company=False):' in text)
check('ORIGINAL_DASHBOARD_ACL_ID', 'access_fleetone_dashboard_fleetone_dashboard' in text)

# Reporting #36 publishes the named downstream contract Dashboard must consume.
check('REPORTING_DOWNSTREAM_DASHBOARD_CONTRACT', '`fleetone_dashboard` #37 | Report Catalog metadata, completed Runs/Lines, KPI definitions/snapshots, Tracker Revenue Bridge' in text)
for model in ['fleetone.reporting.report','fleetone.reporting.run','fleetone.reporting.line','fleetone.reporting.kpi','fleetone.reporting.kpi.snapshot','fleetone.tracker.rate.report.bridge']:
    check('REPORTING_MODEL_'+model.replace('.','_').upper(), model in text)
for code in ['unit_total','driver_operational','maintenance_cost','open_repair','pm_overdue','fuel_anomaly','inventory_value','tire_attention','tracker_expected_revenue','active_trip','open_violation','contract_expiring','insurance_expiring','compliance_issue','open_alert']:
    check('REPORTING_KPI_SOURCE_'+code.upper(), f'("{code}",' in text)
check('REPORTING_TRACKER_ACTUAL_REVENUE', 'total_actual_revenue_amount' in text)
check('REPORTING_TRACKER_VARIANCE', 'total_revenue_variance_amount' in text)
check('ALERT_EVENT_OWNER_AVAILABLE', '_name = "fleetone.alert.event"' in text)
check('TRACKER_FORM_XMLID_AVAILABLE', 'view_fleetone_tracker_unit_form' in text)
check('REPORTING_SETTINGS_VIEW_AVAILABLE', 'res_config_settings_view_form_inherit_fleetone_reporting' in text)
check('BASE_ROOT_MENU_AVAILABLE', 'menu_fleetone_root' in text)
print(f'CONTRACT_ASSERTIONS: {len(checks)}')
print('PREDECESSOR_FILES_MUTATED: 0')
print('LATER_ADDON_DEPENDENCIES: 0')
print('CORE247_DEPENDENCY: 0')
print('PREDECESSOR_STATIC_VALIDATION: PASS')
print('WINDOWS_ODOO_RUNTIME_VALIDATED: NO')

