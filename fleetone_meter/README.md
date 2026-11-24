# Release 19.0.2.2.0 — Batch03 (13 Oktober 2026)

Lihat README_BATCH03_ID.md pada root paket untuk perubahan dan upgrade terbaru. Source/static validation serta 32 isolated source-logic tests telah dijalankan. Runtime Odoo/PostgreSQL/Windows dan cetak PDF belum dijalankan. Dokumentasi source sebelumnya dipertahankan di bawah.

# FleetOne Meter — Odoo 19 Community

`fleetone_meter` is addon **#12** in the standalone FleetOne development order.
It owns authoritative Unit meter devices, odometer/hour-meter/other readings,
meter replacement continuity, meter validation, and controlled cross-module
meter evidence.

## Baseline and ownership

- Project: FleetOne standalone.
- Target: Odoo 19 Community.
- Authoritative source baseline: the active FleetOne export supplied for this build.
- Any file whose basename begins with digit `0` is backup/history and is excluded.
- Functional blueprint: FleetWise Documentation Version 6.
- Canonical Unit master: Odoo `fleet.vehicle`.
- Vehicle meter history/replacement owner: `fleetone_meter`.
- Core247 dependency/integration: forbidden / not applicable.
- Runtime status is always proven separately from source/static validation.

The earlier Vehicle reconstruction explicitly handed `fleetone.vehicle.meter`,
`fleetone.vehicle.meter.line`, and `fleetone.wiz.create.new.meter` to this addon.
Those identities and their field/method contracts are therefore restored here rather
than replaced by a second incompatible meter engine.

## Implemented meter architecture

### Meter Master — `fleetone.vehicle.meter`

A Unit can carry multiple physical/operational meters. Each meter records its type,
unit of measure, serial/device lifecycle, primary designation, physical reading,
continuity offset, effective/lifetime reading, and reading/replacement history.

Only one active primary meter is allowed per Unit. Direct lifecycle changes are
blocked; actions and the replacement wizard perform controlled transitions.

### Meter Reading — `fleetone.vehicle.meter.line`

Readings use `Draft -> Posted -> Void`. Posted readings are protected evidence.
Validation covers non-negative values, chronology, monotonic progression, back-dated
readings, and abnormal jumps. A posted odometer reading can synchronize to Odoo's
native `fleet.vehicle.odometer`; the continuity-adjusted effective value is used so
a physical meter reset does not make Odoo's lifetime odometer go backwards.

### Meter Replacement

`fleetone.wiz.create.new.meter` is the preserved FleetWise-style **Create New Meter**
contract. It closes the old meter, creates a replacement evidence record, creates the
new meter, calculates its continuity offset, and posts the opening reading atomically.

The old compatibility fields `copy_recent_readings` and `carry_pm_schedules` are
preserved safely:
- copied readings become non-authoritative void reference snapshots on the new meter;
- PM carry-forward is recorded as an explicit downstream request for `fleetone_pm`
  rather than creating a forbidden reverse dependency.

### Recover / recalculate

`fleetone.meter.recalculate.wizard` recalculates validation evidence for a date range
without changing posted physical values. This maps the FleetWise Recover Fluid Tickets
intent: a missing back-dated reading can change the correct deltas of later records.

`fleetone.meter.close.gap.wizard` inserts a controlled back-dated reading and can leave
it Draft or post it after normal validation.

## Predecessor integration

- **FleetOne Base / Vehicle:** reuses Unit ID, primary-meter preference, current hour
  meter, current other meter, and Base meter-validation settings.
- **Odoo Fleet:** odometer meter readings can create traceable native
  `fleet.vehicle.odometer` records.
- **Tracker:** Tracker transfer snapshots remain evidence in Tracker; Meter provides
  validation and can create a draft/posted authoritative meter reading according to
  company policy.
- **Documents:** Meter Master, Reading, and Replacement can own classified FleetOne
  document evidence without creating another attachment engine.
- **Component:** component-specific usage counters remain component-owned and do not
  become Unit meter replacement/history.

Later `fleetone_fluid`, `fleetone_fuel`, `fleetone_pm`, `fleetone_repair`,
`fleetone_trip`, reporting, alerts, integration, and AI addons may call the documented
Meter service hooks, but this addon has no executable dependency on them.

## Enterprise UI

Meter Master, Readings, Replacements, and Rules have dedicated Odoo 19 form/list/search
views. The Unit form receives Meter smart buttons and a Meters tab. Meter Master offers
Record Reading, Create New Meter, Retire, Reactivate, Readings, Replacements, Unit,
Odoo Odometer, and Documents actions. One2many reading/replacement rows have real Open
actions. Tracker History receives Validate Meter, Create Meter Reading, and Open Meter
Reading actions.

## Security

Viewer/User/Manager/Auditor/Administrator roles are layered over FleetOne Base roles.
ACLs and multi-company record rules are only the first layer: business methods also
check roles, and Posted/Void evidence cannot be silently edited through RPC/import.
UI invisibility is never the security boundary.

## Validation boundary

`scripts/validate_manifest.py` performs deterministic source/static validation without
importing Odoo. Prepared Odoo tests are included, but this package is not called
runtime-valid until it is installed/upgraded and its tests execute on the user's actual
Windows Odoo 19 environment.

