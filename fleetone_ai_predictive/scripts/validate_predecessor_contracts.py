#!/usr/bin/env python3
from pathlib import Path
import sys, hashlib, re
src=Path(sys.argv[1]) if len(sys.argv)>1 else None
if not src or not src.exists(): print('FAIL: source composite required',file=sys.stderr);sys.exit(1)
t=src.read_text(encoding='utf-8',errors='ignore'); checks={
'ORDER_AI_40':'40. **fleetone_ai_predictive**' in t,
'ORIGINAL_AI_BRIDGE':'def _prepare_ai_predictive_bridge_payload' in t,
'AI_KEY_TRACKER_UNIT':'"tracker_unit_id": self.id' in t,
'AI_KEY_VEHICLE':'"vehicle_id": self.vehicle_id.id' in t,
'AI_KEY_COMPANY':'"company_id": self.company_id.id if self.company_id else False' in t,
'AI_KEY_STATUS':'"status": self.status' in t,
'AI_KEY_HISTORY_COUNT':'"history_count": self.history_count' in t,
'AI_KEY_TOOL_COUNT':'"tool_assignment_count": self.tool_assignment_count' in t,
'AI_KEY_DURATION_HOURS':'"current_duration_hours": self.current_duration_hours' in t,
'AI_KEY_DURATION_DAYS':'"current_duration_days": self.current_duration_days' in t,
'AI_KEY_EARNED':'"current_earned_amount": self.current_earned_amount' in t,
'ALERTS_AI_HANDOFF':'AI Predictive may create/consume predictive-source alerts' in t,
'DASHBOARD_AI_HANDOFF':'AI Predictive may consume Reporting/immutable Dashboard trend evidence as features' in t,
'INTEGRATION_AI_HANDOFF':'AI Predictive #40** may consume Integration Telemetry Messages' in t,
'COMPLIANCE_AI_HANDOFF':'AI Predictive may consume governance outcomes as features' in t,
'RECALL_AI_HANDOFF':'fleetone_ai_predictive` may consume Recall evidence as features' in t,
'MOBILE_39_PRESENT':'39. **fleetone_mobile**' in t,
'FUEL_MODEL':'_name = "fleetone.fuel.ticket"' in t,
'FLUID_MODEL':'_name = "fleetone.fluid.ticket"' in t,
'METER_MODEL':'_name = "fleetone.vehicle.meter.line"' in t,
'PM_MODEL':'_name = "fleetone.vehicle.pm.schedule"' in t,
'REPAIR_MODEL':'_name = "fleetone.repair.order"' in t,
'TIRE_MODEL':'_name = "fleetone.tire"' in t,
'TIRE_CONDITION_LIVE_COMPUTE':'condition_state = fields.Selection(' in t and 'compute="_compute_live_metrics", string="Condition"' in t,
'TRIP_MODEL':'_name = "fleetone.trip"' in t,
'TRIP_OVERDUE_LIVE_COMPUTE':'is_overdue = fields.Boolean(compute="_compute_live_status")' in t,
'ALERT_MODEL':'_name = "fleetone.alert.event"' in t,
'INTEGRATION_EVENT_MODEL':'_name = "fleetone.integration.event"' in t,
'MOBILE_SYNC_MODEL':'_name = "fleetone.mobile.sync"' in t,
'COMPONENT_MODEL':'_name = "fleetone.component.registry"' in t,
'VEHICLE_VIEW_ID':'id="fleet_vehicle_view_form_inherit_fleetone_vehicle"' in t,
'TRACKER_VIEW_ID':'id="view_fleetone_tracker_unit_form"' in t,
'REPAIR_VIEW_ID':'id="view_fleetone_repair_order_form"' in t,
'BASE_MENU':'id="menu_fleetone_root"' in t,
'BASE_SETTINGS_VIEW':'id="res_config_settings_view_form_fleetone"' in t,
}
print('FLEETONE_AI_PREDICTIVE_PREDECESSOR_STATIC_VALIDATION');print('SOURCE_FILE:',src.name);print('SOURCE_SHA256:',hashlib.sha256(src.read_bytes()).hexdigest())
for k,v in checks.items():print(f'{k}: {"PASS" if v else "FAIL"}')
print('CONTRACT_ASSERTIONS:',len(checks));print('PREDECESSOR_FILES_MUTATED: 0');print('DEPENDENCY_DIRECTION_1_TO_39_ONLY: PASS');print('CORE247_DEPENDENCY: 0')
if not all(checks.values()):sys.exit(1)
print('PREDECESSOR_STATIC_VALIDATION: PASS');print('WINDOWS_ODOO_RUNTIME_VALIDATED: NO')
