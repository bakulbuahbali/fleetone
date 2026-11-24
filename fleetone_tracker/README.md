# Release 19.0.2.2.0 — Batch03 (13 Oktober 2026)

Lihat README_BATCH03_ID.md pada root paket untuk perubahan dan upgrade terbaru. Source/static validation serta 32 isolated source-logic tests telah dijalankan. Runtime Odoo/PostgreSQL/Windows dan cetak PDF belum dijalankan. Dokumentasi source sebelumnya dipertahankan di bawah.

# FleetOne Tracker

`fleetone_tracker` is addon #11 in the standalone FleetOne Odoo 19 Community application.
It owns operational unit-location tracking, controlled Unit Transfer, location history,
FleetWise-style *should-have-earned* calculation, and GPS/telematics device assignment history.

## Canonical architecture

- **Unit master:** standard Odoo `fleet.vehicle`; no duplicate vehicle master.
- **Tracker Master:** `fleetone.tracker.unit`, exactly one row per FleetOne-managed Unit.
- **Location master:** `fleetone.tracker.location`.
- **Rate master:** `fleetone.tracker.rate`.
- **Operational location evidence:** `fleetone.tracker.history`.
- **GPS device master:** `fleetone.vehicle.tracker.device`.
- **GPS installation history:** `fleetone.vehicle.tracker.assignment`.
- **Immutable GPS lifecycle evidence:** `fleetone.vehicle.tracker.history`.

Tracker Master location is not edited directly. The **Transfer Unit** workflow closes the
current history period, creates the next history period, captures an optional meter snapshot,
and refreshes Tracker Master. This follows the FleetWise Tracker boundary while adapting it
to Odoo workflows.

## Enterprise behavior

- statusbars and controlled lifecycle actions;
- professional list, form, and search views for every persistent Tracker-owned model;
- Tracker smart buttons on Unit/Vehicle;
- Transfer Unit body buttons and modal wizard;
- One2many row actions for location and GPS assignment evidence;
- automatic Tracker Master provisioning for FleetOne-managed Units;
- company-scoped record rules and Tracker role hierarchy;
- backend lifecycle guards that do not trust client context flags;
- immutable GPS device-event history;
- rate, rounding, minimum/maximum and duration logic for should-have-earned analysis;
- Odoo 19 `models.Constraint` database backstops; no legacy `_sql_constraints`.

## Deliberate ownership boundaries

The original source mixed Tool Tracker into addon #11. FleetWise itself separates Tracker
from Tool Tracker, and the FleetOne development order assigns Tool Inventory and Tool to
addons #30 and #31. Therefore tool models are documented as downstream handoffs and are not
executed by this addon. Meter values captured during Unit Transfer are snapshots only; the
authoritative meter engine belongs to `fleetone_meter` #12.

## Dependencies

This addon may use standard Odoo modules and completed FleetOne addons #1 through #10 only.
It has **no Core247 dependency** and no executable dependency on a later FleetOne addon.

## Runtime status

The packaged source is statically validated and prepared for Windows Odoo 19 install/upgrade
testing. Runtime acceptance is deliberately not claimed until Odoo actually executes it.

