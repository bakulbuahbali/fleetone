# FleetOne Meter — Full Structural Inventory

## Project identity

- Project: FleetOne standalone
- Addon: `fleetone_meter` (#12)
- Target: Odoo 19 Community
- Canonical Unit Master: `fleet.vehicle`
- Active-source backup exclusion: every basename beginning with digit `0`
- Core247 dependency/integration: forbidden

## Persistent models owned by Meter

| Model | Purpose | Key enterprise surface |
|---|---|---|
| `fleetone.vehicle.meter` | Physical/logical Unit Meter Master | meter type/UoM, device lifecycle, primary designation, continuity offset, current reading, replacement/document/anomaly navigation |
| `fleetone.vehicle.meter.line` | Authoritative Meter Reading evidence | Draft/Posted/Void, physical and lifetime values, deltas, validation, Odoo odometer trace, Tracker trace, documents |
| `fleetone.meter.replacement` | Immutable replacement/cutover evidence | old/new meters, cutover readings, lifetime continuity, PM carry intent, copied-reading intent |
| `fleetone.meter.rule` | Company/class/Unit validation policy | monotonic rule, max jump, warning/error behavior, back-date policy |

## Transient models owned by Meter

| Model | Purpose |
|---|---|
| `fleetone.wiz.create.new.meter` | FleetWise-style controlled Create New Meter cutover |
| `fleetone.meter.recalculate.wizard` | Re-evaluate validation/delta chain without rewriting physical evidence |
| `fleetone.meter.close.gap.wizard` | Controlled insertion of missing/back-dated Meter evidence |

## Predecessor model extensions

| Model | Meter extension responsibility |
|---|---|
| `fleet.vehicle` | meter summary/counts, primary Meter navigation, Record Reading/Create Primary/Replace actions, auto-provision trigger |
| `fleet.vehicle.odometer` | traceable links back to FleetOne Meter/Reading and protection of Meter-created native evidence |
| `fleetone.tracker.unit` | authoritative Meter summary and actions from Tracker Master |
| `fleetone.tracker.history` | preserves active Meter bridge contract; validates Tracker snapshot and can create authoritative Meter Reading |
| `fleetone.transfer.unit.wizard` | converts closed Tracker transfer meter snapshot to no/draft/posted Meter evidence by company policy |
| `fleetone.document` | document scope/linkage for Meter Master, Reading, and Replacement evidence |
| `res.company` | Meter policy defaults |
| `res.config.settings` | company Meter policy UI |

## Historical Vehicle handoff preserved

### `fleetone.vehicle.meter`

Preserved field identities: `active`, `company_id`, `current_date`, `current_value`, `device_install_date`, `device_remove_date`, `device_serial`, `is_primary`, `last_line_id`, `line_ids`, `meter_type`, `name`, `note`, `sequence`, `sync_to_fleet_odometer`, `uom`, `vehicle_id`.

Preserved method identities: `_check_device_dates`, `_check_primary_meter`, `_compute_company_id`, `_compute_current_value`, `_get_last_posted_line`, `_prepare_fleet_odometer_vals`, `action_open_readings`, `create`.

### `fleetone.vehicle.meter.line`

Preserved field identities: `company_id`, `date`, `delta`, `fleet_odometer_id`, `meter_id`, `note`, `reference`, `source`, `state`, `value`, `vehicle_id`.

Preserved method identities: `_check_monotonic_when_posted`, `_compute_delta`, `_get_previous_posted_line`, `action_post`, `action_set_to_draft`, `action_void`, `create`, `write`.

### `fleetone.wiz.create.new.meter`

Preserved field identities: `carry_pm_schedules`, `close_old_date`, `close_old_value`, `copy_recent_readings`, `meter_id`, `meter_type`, `new_device_serial`, `new_is_primary`, `new_meter_name`, `new_sync_to_fleet_odometer`, `note`, `start_new_date`, `start_new_value`, `uom`, `vehicle_id`.

Preserved method identities: `_validate_cutover`, `action_confirm`, `default_get`.

## Active original Meter bridge preserved

`fleetone.tracker.history` preserves `meter_bridge_enabled`, `meter_validation_state`, `meter_validation_note`, `meter_log_reference`, `meter_delta_variance`; methods `_prepare_meter_bridge_payload`, `action_validate_meter_bridge`, `_check_meter_bridge_values` remain executable.

`fleetone.tracker.unit._prepare_meter_bridge_payload()` preserves the active payload contract: `tracker_unit_id`, `vehicle_id`, `company_id`, `status`, `tracker_enabled`, `current_location_id`, `current_location_type`, `current_start_datetime`, `current_duration_hours`, and `current_duration_days`. New Meter summary keys are additive.

## User interface inventory

All four persistent Meter-owned models have dedicated Form + List + Search views. Core actions include statusbars, Record/Post/Void/Reset/Replace/Retire/Recalculate/Close Gap actions, smart buttons, Unit/Tracker/Documents integration, and One2many row navigation.

## Security inventory

- Meter privilege category
- Viewer, User, Manager, Auditor, Administrator groups
- 20 ACL rows, including preserved legacy ACL XML-ID alias
- company record rules for all four persistent models
- backend workflow/immutability guards beyond ACL/UI

## Test inventory

Prepared post-install Odoo test suite: **48 test methods** across Meter Master, Reading, Replacement, integration, and backend security. Prepared tests are not runtime evidence until Odoo executes them.

