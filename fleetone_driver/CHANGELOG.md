
# 19.0.2.2.0 — 29 Oktober 2026

FO-002/003/005: penjelasan personel, bridge Future Driver, proteksi kontak native.

Validasi paket terbaru ada pada validation/STATIC_VALIDATION.json di root ZIP. Runtime Odoo belum dijalankan di lingkungan penyusunan.


## 19.0.2.1.0 — 2026-10-13

Batch correction menggunakan export 20261012-224018. Detail perubahan ada dalam README_BATCH_ID.md pada root paket.

## 19.0.2.0.2 — 2026-10-12 — Runtime Cleanliness R2

Effective label and unsupported tracking parameter corrections. R1 business changes preserved. Source checks strengthened to include False-valued parameters and related metadata. Target Windows runtime/UI validation pending.

## 19.0.2.0.1 — 2026-10-12 — Runtime Cleanliness R1

canonical compute dependency; release version; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


# Changelog

## 19.0.2.0.0

- Rebuilt `fleetone_driver` from the active FleetOne source, excluding basename-`0*` backups.
- Reconciled later-domain models to their named downstream owners without reverse dependencies.
- Replaced legacy `_sql_constraints` in Driver-owned executable code with Odoo 19 `models.Constraint`.
- Hardened Driver Code, partner/employee identity, company consistency, lifecycle, archive, and delete rules.
- Added controlled Driver lifecycle, immutable status history, and unlimited structured notes.
- Completed professional Driver, Note, History, HR Employee, Contact, and Unit UI integration.
- Added Driver User / Compliance Officer / Auditor / Manager security.
- Added source validator, enterprise evidence documents, and meaningful Odoo test sources.



