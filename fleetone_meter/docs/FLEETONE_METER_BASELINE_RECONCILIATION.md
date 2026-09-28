# FleetOne Meter — Baseline Reconciliation

## Active original addon

The supplied FleetOne export contains 16 `fleetone_meter` files. Two basenames begin
with digit `0` and are therefore user-designated backup/history files. The remaining
14 active filenames were treated as the original Meter baseline.

The active original implementation contained an unfinished scaffold plus Meter bridge
extensions on Tracker Unit and Tracker History. The corrected addon preserves the active
scaffold filenames where they are harmless, preserves the bridge field/method contracts,
and replaces the unfinished core with the named-owner Meter engine.

## Predecessor handoff reconciliation

The completed `fleetone_vehicle` predecessor had already assigned the following
historical contracts to addon #12:

- `fleetone.vehicle.meter`
- `fleetone.vehicle.meter.line`
- `fleetone.wiz.create.new.meter`

Those persistent/transient identities, the enumerated predecessor fields, and callable
methods are restored in this addon. They are not renamed into a new parallel meter API.

## FleetOne Base / Vehicle integration

FleetOne Base already owns policy/configuration such as `fleetone_enforce_meter_increase`
and `fleetone_max_meter_jump`, plus Unit summary fields such as primary meter type, hour
meter, and other meter. The corrected Meter addon consumes those settings as fallback
validation policy and updates Vehicle-owned summary fields through Vehicle's controlled
internal-write API.

Meter does not alter Unit identity ownership: `fleet.vehicle` remains canonical.

## Tracker integration

Tracker remains owner of Unit location/movement history. The completed Tracker addon
explicitly treats transfer `meter_value` as movement evidence and leaves authoritative
Meter history to addon #12. The corrected bridge therefore validates Tracker snapshots
and creates no/draft/posted Meter Reading evidence according to company policy.

The inherited Tracker History form was checked against the actual predecessor structure:
its predecessor has no existing smart-button box, so Meter inserts its own standard
`oe_button_box` before the title instead of using an XPath that would fail at view load.

## Documents integration

FleetOne Documents is reused as the document/evidence owner. Meter adds a `meter` scope
and links for Meter Master, Meter Reading, and Meter Replacement. It does not duplicate
attachment/version/security engines.

## External-ID compatibility check

All predecessor XML IDs referenced by the Meter views were checked against the supplied
current FleetOne export, including the Vehicle form/list, Tracker form/settings/wizard,
and Documents form/list/search views.

## Later-addon boundary

No addon #13-#40 is declared as an executable dependency. Future Inventory, Fluid, Fuel,
PM, Repair, Trip, Reporting, Alerts, Integration, Mobile, and AI addons consume Meter
contracts in the forward direction.

