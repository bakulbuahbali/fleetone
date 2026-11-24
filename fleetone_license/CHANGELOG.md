## 19.0.2.2.0 — 2026-10-13

Batch03 berdasarkan export 20261013-012107; rincian ada pada README_BATCH03_ID.md.

# Changelog

## 19.0.2.0.2 — 2026-10-12 — Runtime Cleanliness R2

Effective label and unsupported tracking parameter corrections. R1 business changes preserved. Source checks strengthened to include False-valued parameters and related metadata. Target Windows runtime/UI validation pending.


## 19.0.2.0.1 — 2026-10-12 — Runtime Cleanliness R1

canonical compute dependency; related default; release validation metadata; release version; tracking/mail.thread; unique field labels; unsupported auto_join; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.2.0.0 — Full Corrected Addon

- Rebuilt addon #9 from the active supplied FleetOne source.
- Excluded every backup/history file whose basename begins with digit `0`.
- Reused the canonical `fleetone.license.type` moved early to addon #8.
- Reclaimed `fleetone.vehicle.license`, `fleetone.permit`, and the vehicle
  licensing extension handed off by addon #8.
- Reconciled the original `fleetone.unit.license` as the shared Unit document
  master with Vehicle License / Permit specializations.
- Converted the overlapping `fleetone.employee.license` into a read-only
  compatibility index over canonical addon #8 evidence.
- Replaced legacy `_sql_constraints` with Odoo 19 constraints / Python
  validations.
- Added backend lifecycle and identity guards, multi-company security, renewal
  wizard, scheduled expiry processing and enterprise-grade UI.
- Added deterministic validation and prepared Odoo tests.

