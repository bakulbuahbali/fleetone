# Changelog

## 19.0.2.0.1 — 2026-10-12 — Runtime Cleanliness R1

release validation metadata; release version; required priority migration; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.2.0.0
- Rebuilt the legacy tutorial scaffold as a supplemental Maintenance Recall Workbench outside the official 40-addon order.
- Kept `fleetone_recall` as canonical Campaign/Unit/Event owner; no duplicate Recall lifecycle model was introduced.
- Added immutable maintenance review checkpoints and a bounded Review & Snapshot wizard.
- Added maintenance priority, next-review governance, execution attention state and review provenance on Recall Campaigns.
- Added Workshop, Alerts, AI Prediction and Integration evidence navigation using exact latest-source owner contracts.
- Preserved the historical Maintenance Recall ACL XML ID as a safe read-only alias to canonical Recall Campaign.
- Excluded digit-prefixed backups and used Odoo 19 `models.Constraint`; no legacy `_sql_constraints`.
- Added Enterprise Development Guardrail Hard Gates 0–15, deterministic validators, negative mutation tests and prepared Odoo runtime tests.
