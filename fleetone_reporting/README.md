
# Release Batch 04 — 19.0.2.3.0

License dan Permit dibaca sekali dari parent fleetone.unit.license; credential mencakup Medical. Scope expiry memakai tanggal akhir report. Laporan Repair/Maintenance berisi fact per job dengan filter kode, departemen dan lokasi serta alokasi tax.

Baca `../README_BATCH04_ID.md`, `../GAP_MATRIX_BATCH04_ID.md` dan `../UAT_BATCH04_ID.md` untuk perubahan lintas addon, migrasi dan langkah upgrade. Static validation terbaru ada di `BATCH04_STATIC_VALIDATION.txt`. Tes runtime baru bertag `fleetone_batch04`; belum dieksekusi di lingkungan penyusun paket.

Dokumentasi sumber sebelumnya di bawah dipertahankan sebagai riwayat. Bila berbeda, kontrak release Batch 04 di atas dan dokumen paket adalah acuan terbaru.

---

# FleetOne Reporting — Odoo 19 Community

## 19.0.2.0.3 — delegated Vehicle License expiry ordering closure

Windows runtime proved that `fleetone.vehicle.license.expiry_date` is searchable through delegated inheritance but non-stored on the child model and therefore illegal in SQL `ORDER BY`. Reporting keeps expiry filtering and compliance semantics unchanged, searches the bounded child set using stored `unit_license_id, id`, then performs deterministic Python sorting on the already-fetched expiry values.

The same Compliance/Expiry family was audited: Contract `date_end`, Insurance Policy `date_end`, Compliance Task `due_date`, and Alert `first_detected_at` remain stored owner fields and continue through guarded SQL ordering. Driver license/certification already use stored-ID ordering with expiry evaluation after search.

# FleetOne Reporting — Odoo 19 Community

## 19.0.2.0.2 — live-field SQL safety for Reporting and KPI

Windows runtime evidence on L2 Exception & Control proved that `fleetone.vehicle.pm.schedule.next_due_date` is computed/non-stored and cannot be used in PostgreSQL ORDER BY. The fixed PM Due adapter orders by stored deterministic owner fields and evaluates live due evidence only after the bounded ORM search.

All fixed Reporting source domains and ORDER BY expressions now pass explicit runtime searchability/storage guards. The 15-KPI family was audited at the same time; Tire Attention uses bounded live evaluation for non-stored `condition_state`, while PM Due/Contract/Insurance computed filters remain valid only where their owner fields expose explicit ORM search adapters.

# FleetOne Reporting — 19.0.2.0.1 Runtime Closure

Windows runtime evidence on 2026-09-27 proved that L1 Operational / Transaction failed while normalizing Fuel facts: `fleetone.fuel.ticket.driver_id` is `hr.employee`, but `fleetone.reporting.line.driver_id` is `fleetone.driver`. Numeric Many2one IDs are now never copied across comodels. Reporting resolves typed Vehicle/Driver/Partner/Location identities, bridges HR Employee to the canonical FleetOne Driver through `fleetone.driver.employee_id`, validates normalized relation targets/company before INSERT, and isolates each Reporting Run in a database savepoint so SQL/constraint failure evidence remains writable.

All 33 fixed report adapters and 15 KPI sources remain in scope. No report/KPI definition, predecessor ownership, ACL, record rule, or source business workflow is reduced.

Source authority:
- latest technical composite SHA-256: `6cc39a7f05e814c9cd6a255b9e8dffc0eb6655f38718e30a9f7113cfc8241f92`
- governing Model-by-Model SHA-256: `1483896df0fcdf326139c1828008dc3b110b816dd93041d28bd53e6fa036d61b`
- Windows runtime log SHA-256: `53b61bd1f8024140b0a492b276ad5b4b0d8c583a3e7885395b3b19cdf7816dc3`
- Windows runtime acceptance for 19.0.2.0.1: NOT YET CLAIMED

# FleetOne Reporting — Odoo 19 Community

`fleetone_reporting` is FleetOne addon **#36 of 40**: the governed enterprise reporting layer above operational, governance, alert, and commercial owners and below the dedicated `fleetone_dashboard` visualization layer.

## What this addon owns

- a fixed-code Report Catalog with 33 cross-domain report types;
- governed Report Runs and immutable normalized analytical lines;
- reusable Saved Filters and scheduled report execution;
- fixed KPI definitions and immutable KPI snapshots;
- the historical `fleetone.tracker.rate.report.bridge`, preserved and made idempotent;
- QWeb/PDF summaries and native CSV exports;
- native Odoo List/Form/Search/Pivot/Graph analytical UX.

It **does not** replace the authoritative Unit, Driver, Meter, Inventory, Fuel, Tire, Repair, Workshop, Trip, Contract, Insurance, Compliance, Alert, Purchase, or Accounting owners. It reads their evidence through fixed code-owned adapters. Source drill-down deliberately executes without `sudo()` so predecessor ACLs and record rules remain authoritative.

## Preserved original Reporting contracts

The original active `fleetone_reporting` source published three executable contracts. This corrected addon preserves all of them:

1. `fleetone.tracker.history`: `reporting_bridge_enabled`, `reporting_bucket_date`, `reporting_ready`; `_compute_reporting_bucket_date()`, `_compute_reporting_ready()`, `_prepare_reporting_bridge_payload()`, `action_push_to_reporting_bridge()`.
2. `fleetone.tracker.unit._prepare_reporting_bridge_payload()` with its original nine keys.
3. `fleetone.tracker.rate.report.bridge` with its original model identity, original fields, `_prepare_bridge_vals_from_history()`, and `build_from_tracker_history()`.

The bridge rebuild is now idempotent and role-governed: an existing reporting bucket is recomputed from Tracker owner facts instead of incremented repeatedly. Run creation/lifecycle evidence, Schedule lifecycle, cross-company Unit/Driver/User scopes, and daily KPI snapshot uniqueness are also backend-protected rather than relying on UI visibility.

## Report coverage

Cost, Unit, Component, Driver, Vehicle License, Driver Credential, Documents, Tracker Revenue, Meter, Inventory, Fluid, Fuel, Transfer, Supplies, Purchase, Tire, PM, Tickler, Repair, Workshop, Maintenance History, Recall, Assignment, Trip, Payroll Productivity, Violations, Tools, Vendors, Contracts, Insurance Policy, Insurance Claim, Compliance, and Alerts.

## Deliberate owner boundary

The old design document mentioned a custom OWL/dashboard client action. The authoritative addon order assigns **dashboard visualization to #37 `fleetone_dashboard`**. #36 therefore publishes stable KPI snapshots, report facts, pivot/graph surfaces, and downstream contracts for #37; it does not create a reverse dependency or duplicate Dashboard ownership.

## Runtime acceptance

Static/source validation is not an Odoo registry test. Before production use, execute a real fresh install and upgrade on the target Odoo 19 CE database and run the prepared test suite. See `docs/FLEETONE_REPORTING_RUNTIME_TESTING.md`.




## Digital Inspections 19.0.3.0.0

This full addon is included in the seven-addon Digital Inspections batch. Read README_UPGRADE_ID.md, MANUAL_DIGITAL_INSPECTIONS_ID.md and UAT_DIGITAL_INSPECTIONS_ID.md in the package root. AlertOne integration is deferred. Runtime acceptance on the target Odoo 19 database is required.
