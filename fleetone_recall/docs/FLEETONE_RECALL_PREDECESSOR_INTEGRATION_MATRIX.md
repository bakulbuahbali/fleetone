# FleetOne Recall — Predecessor Integration Matrix

| Predecessor | Reused canonical contract | Recall usage | Boundary |
|---|---|---|---|
| `fleetone_base` | FleetOne menu/security/company masters | role hierarchy, company context, department/location/class | no duplicate foundation |
| `fleetone_vehicle` | canonical `fleet.vehicle` Unit UI/lifecycle | smart Recalls, Unit selection and snapshots | no second Unit master |
| `fleetone_driver` | `fleetone.driver` + vehicle current-driver bridge | Employee/Driver snapshot per Recall Unit | no HR/assignment engine |
| `fleetone_vendor` | `fleetone.vendor` outside-repair qualification | optional vendor for outside Recall Repair Orders | no vendor duplicate |
| `fleetone_pm` | `fleetone.pm.repair.code` | campaign Repair Code; cost/component/hour defaults for Repair Job | no PM due engine duplicate |
| `fleetone_tickler` | `fleetone.vehicle.tickler` and its workflow/security | controlled Recall-origin Tickler generation + provenance | Tickler remains owner |
| `fleetone_repair` | `fleetone.repair.order` + `fleetone.repair.job` and workflow/security | controlled Recall-origin RO generation + one Repair Job + provenance | Repair remains owner |
| `fleetone_workshop` | workshop execution/capacity ownership | documented owner boundary only | no direct dependency needed because Recall does not create workshop assignments |
| `fleetone_maintenance_history` | `fleetone.maintenance.history` | stored Recall provenance and smart navigation from history | History remains read snapshot owner |

## Exact latest-source contract checks

The latest source was checked for the technical IDs and APIs consumed by Recall, including:

- `fleetone_vehicle.fleet_vehicle_view_form_inherit_fleetone_vehicle`
- `fleetone_repair.view_fleetone_repair_order_form`
- `fleetone_tickler.view_fleetone_tickler_form`
- `fleetone_maintenance_history.view_maintenance_history_form`
- `fleetone_repair.menu_fleetone_repair_root`
- Repair Viewer/User groups, Tickler Viewer/User groups, and Maintenance History Viewer group
- Repair state values `draft/open/in_progress/waiting_parts/waiting_vendor/ready_to_close/closed/cancelled`
- Tickler state values `draft/open/done/cancelled`
- `fleetone.pm.repair.code.cost_code_id`, `.component_category_id`, `.estimated_hours`
- `fleetone.repair.job` fields used by generated Recall work

`PREDECESSOR_CONTRACT_RECONCILIATION: PASS` for source/static scope.

