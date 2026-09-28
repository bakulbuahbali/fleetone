# FleetOne PM — Full Structural Inventory

## Original active baseline

The latest user-supplied source export contains **15** `fleetone_pm` file blocks. Two are backup/history because their basenames begin with digit `0`: `00__manifest__.py` and `models/00__init__.py`. They are excluded from the implementation baseline. The authoritative active baseline therefore contains **13 files**.

The only active executable ORM contract in that baseline is the `fleetone.tracker.unit` extension in `models/tracker_unit_inherit.py`. It contains `_prepare_pm_bridge_payload()` with these exact eight keys: `tracker_unit_id`, `vehicle_id`, `company_id`, `status`, `tracker_enabled`, `current_location_id`, `current_location_type`, `history_count`.

The remaining active Python/controller/view/demo files are commented Odoo tutorial scaffold. They contain no FleetOne business ORM implementation. The active manifest and `docs/folder_file_structure.md`, however, preserve real PM intent: PM Group templates, Unit schedules, Due PM board, reminders, Create/Update Schedule utility, completion/rescheduling, reports, settings and future RO/WO integration.

The original active ACL file contains external ID `access_fleetone_pm_fleetone_pm`, pointing to a nonexistent tutorial model and broad `base.group_user` CRUD. The corrected addon preserves that external ID but repoints it to the canonical Unit PM Schedule and hardens it to PM User with no unlink.

## Relocated predecessor contracts recovered here

- `fleetone_base` owns `fleetone.pm.group`, Unit `fleetone_pm_group_id`, PM Days/Miles/Hours buffers and FleetOne root/security foundations. PM extends that owner; it does not recreate it.
- `fleetone_vehicle` explicitly moved `fleetone.vehicle.pm.schedule` and Create/Update PM utility ownership to `fleetone_pm`.
- The earlier Unit PM Schedule contract is recovered without loss: Unit, Repair Code, PM Group, EACH/AT, FLOATING/REGULAR, Service Level, Days/Miles/Hours/Fuel/Other intervals, schedule start, last service, last due, current evidence, next due, due state and `mark_pm_done` compatibility.
- `fleetone_meter` owns physical/lifetime Meter values and Meter Replacement evidence. PM consumes `current_effective_value` so replacement does not reset PM lifetime thresholds.
- `fleetone_fuel` remains Fuel transaction authority; PM only reads posted cumulative evidence for the configured Fuel UoM.
- `fleetone_tracker` remains Tracker authority; the original bridge payload is preserved exactly.

## Final persistent PM owners

- `fleetone.pm.repair.code` — PM work/task master with Cost Code and optional Component Category context.
- `fleetone.pm.group.line` — FleetWise PM Group Schedule template item.
- `fleetone.vehicle.pm.schedule` — canonical Unit PM Schedule and live Due PM engine.
- `fleetone.pm.completion` — immutable PM service evidence, distinguishing historical baseline from actual PM completion.

## Final extensions

- `fleetone.pm.group` — template lines, counts, Service template synchronization and navigation.
- `fleet.vehicle` — FleetWise auto-generation/group-change synchronization and PM smart navigation.
- `fleetone.tracker.unit` — exact original payload plus Due PM navigation.
- `fleetone.meter.replacement` — PM continuity evidence/navigation without rewriting Meter history.
- `fleetone.vehicle.meter.line` — non-invasive PM refresh after Meter lifecycle actions for actors who already hold PM access.
- `fleetone.fuel.ticket` — non-invasive PM refresh after Fuel posting/synchronization for actors who already hold PM access.
- `res.config.settings` — PM-specific Fuel/Other due-soon buffers and group-change synchronization switch.

## Final transient models

- `fleetone.pm.schedule.sync.wizard` — Create/Update PM Schedule utility.
- `fleetone.pm.complete.wizard` and line — actual PM completion/service-level package selection.
- `fleetone.pm.history.baseline.wizard` — one-time Last Service baseline establishment for existing Units after schedule synchronization.
- `fleetone.pm.service.package.wizard` and line — read-only future Repair bridge preview.

## Scaffold disposition

Commented tutorial controllers, tutorial `name/value` model, public templates, generic demo data and generic tutorial views are `REJECT_WITH_REASON`: they implement no PM business capability and would add unnecessary public/UI surface. Valid PM intent from the active manifest/design document is implemented in the named production files above.

