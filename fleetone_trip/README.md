



# Release Batch 04 — 19.0.2.3.0

Inspection dapat dibuat langsung untuk Unit tanpa Trip. Dimensi meter dipilih eksplisit dan posting melalui owner Meter sebelum inspection menjadi Posted; pengulangan tidak membuat evidence baru.

Baca `../README_BATCH04_ID.md`, `../GAP_MATRIX_BATCH04_ID.md` dan `../UAT_BATCH04_ID.md` untuk perubahan lintas addon, migrasi dan langkah upgrade. Static validation terbaru ada di `BATCH04_STATIC_VALIDATION.txt`. Tes runtime baru bertag `fleetone_batch04`; belum dieksekusi di lingkungan penyusun paket.

Dokumentasi sumber sebelumnya di bawah dipertahankan sebagai riwayat. Bila berbeda, kontrak release Batch 04 di atas dan dokumen paket adalah acuan terbaru.

---

# FleetOne Trip — Odoo 19 Community

`fleetone_trip` is addon **#27** in the standalone FleetOne sequence. It owns the
operational Trip lifecycle after Unit/Driver Assignment #26: route planning,
dispatch, stops, manifest evidence, pre/post-trip inspection, bounded trip
expenses, tracker snapshots, meter evidence, completion KPI and immutable audit
history.

## Ownership boundary

The canonical Unit remains `fleet.vehicle`, Driver remains `fleetone.driver`,
Assignment remains `fleetone.assignment` / `.line` / `fleetone.driver.assignment`,
Tracker remains `fleetone.tracker.unit`, Meter remains `fleetone.vehicle.meter.line`,
Fuel remains `fleetone.fuel.ticket`, and maintenance findings remain
`fleetone.vehicle.tickler`. Trip links and consumes those contracts; it does not
replace their owners or bypass their security.

Trip may depend only on standard Odoo and FleetOne predecessors #1–#26. Payroll
Time #28, Violation #29, Tool #30/#31, Contract #32 and every later addon remain
downstream consumers only.

## Enterprise scope

- Draft → Planned → En Route → Completed / Cancelled lifecycle with backend guards.
- Reusable routes and ordered route stops.
- Canonical Unit/Driver and optional active Assignment-line provenance.
- Tracker start/end location snapshots without mutating Tracker ownership.
- Start/end odometer and hour-meter evidence plus navigation to canonical Meter readings.
- Generic manifest lines that avoid pulling Stock ownership into addon #27.
- Pre-trip and post-trip inspection history with pass/fail checklist and optional canonical Tickler creation when the operator also owns Tickler User permission.
- Trip expenses with manager approval/rejection; no accounting posting is fabricated.
- Operational KPI: distance, duration, delay, on-time status, average speed, stop/manifest completion.
- Search/List/Form/Kanban/Calendar and Pivot/Graph where analysis is justified.
- Statusbar, action buttons, smart buttons, body actions and One2many row buttons backed by real methods.
- Multi-company ACLs, record rules, immutable Trip Event evidence and backend authorization.
- QWeb Trip Sheet and Trip Completion reports.
- Hourly schedule-review activity cron without duplicate activity spam.

## FleetWise direction

FleetWise V6 does not document a dedicated Trip module. The directly relevant
FleetWise behavior is the Pre Trip Inspection workflow: choose Unit and Employee,
record odometer/hour meter, pass/fail and comment, then post the inspection into
history. FleetOne preserves that intent while keeping the Odoo Meter owner
separate; Trip stores inspection meter snapshots and links to canonical meter
records instead of bypassing Meter authorization.

The current FleetOne Trip folder's enterprise structure document additionally
names route, stops, expenses, events, KPI, wizards and reports. Those intents are
implemented owner-safely. Portal/API, external map JavaScript, GPX/CSV import,
Stock Picking mass assignment and accounting posting are not fabricated from
scaffold comments; they are explicit downstream or future contracts.

## Validation boundary

The package is source/static validated. Real Windows Odoo 19 install, upgrade,
permissions, workflows, cron and PDF rendering remain separate runtime gates.






## Digital Inspections 19.0.3.0.0

This full addon is included in the seven-addon Digital Inspections batch. Read README_UPGRADE_ID.md, MANUAL_DIGITAL_INSPECTIONS_ID.md and UAT_DIGITAL_INSPECTIONS_ID.md in the package root. AlertOne integration is deferred. Runtime acceptance on the target Odoo 19 database is required.
