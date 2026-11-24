## 19.0.2.1.0 — 2026-10-13

Batch correction menggunakan export 20261012-224018. Detail perubahan ada dalam README_BATCH_ID.md pada root paket.

# Changelog

## 19.0.2.0.2 — 2026-10-12 — Runtime Cleanliness R1

release validation metadata; release version; tracking/mail.thread; unique field labels; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.2.0.1

- Fixed Odoo 19 runtime view validation for Driver compliance filters.
- Added explicit search methods for non-stored aggregate Driver compliance fields.
- Preserved time-sensitive live compliance semantics without converting the aggregate fields into stale stored snapshots.
- Added a computed-field searchability static gate and runtime-oriented tests.
- No model ownership, workflow, security, field semantics, or downstream architecture was removed or redesigned.

## 19.0.2.0.0

- Rebuilt addon #8 as a standalone FleetOne Driver License & Certification owner.
- Removed reverse dependencies on later `fleetone_license` and `fleetone_documents` addons.
- Reclaimed Driver License, Medical and Training contracts handed off by addon #7.
- Added canonical shared `fleetone.license.type` master for current and future licensing consumers.
- Added controlled lifecycle/renewal workflow and private backend authorization token.
- Added daily expiry refresh to prevent time-based stored status from becoming stale.
- Added professional form/list/search UX, Driver/Employee/Contact integration and One2many row actions.
- Added role security, multi-company rules, tests, deterministic validator and enterprise guardrail documents.
- Vehicle License and Permit engines formally assigned to `fleetone_license` #9 instead of creating reverse dependency.

