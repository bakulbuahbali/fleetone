# Changelog

## 19.0.2.0.4 — 2026-10-12 — Runtime Cleanliness R1

release validation metadata; release version; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.2.0.3
- Closed the AI feature-source runtime contract for live/non-stored predecessor fields.
- Tire `condition_state` and Trip `is_overdue` are now evaluated only after bounded Vehicle-scoped searches; neither is sent to SQL domains.
- Added a shared searchability guard that permits stored fields or computed fields with explicit search adapters and fails closed on live-only SQL-domain regressions.
- Audited Repair, PM, Fuel, Fluid, Meter, Tire, Trip, Alerts, Integration, Mobile, Component and Tracker feature sources as one family.
- Added negative mutation coverage for searchability-guard loss and Tire/Trip SQL regressions.
- Reuse exact immutable Feature Snapshot evidence by `(company, vehicle, feature_hash)` before create, preventing repeated scoring from colliding with the unique evidence contract.


## 19.0.2.0.2
- Bounded Odoo 19 runtime repair for AI Explanation Search View validation.
- Removed invalid `name` reference from `fleetone.ai.explanation` Search View and exposed `feature_label` instead.
- Audited all owned/transient AI view field references against current model declarations; no other mismatch remained.
- Hardened deterministic validation with model↔view field, inline relation, object-button, search-domain, and group-by contract checks.
- Added negative mutation coverage for unknown fields in owned Odoo views.


## 19.0.2.0.1
- Bounded Odoo 19 runtime repair for `res.groups` security loading.
- Replaced legacy `category_id` on AI `res.groups` with Odoo 19 `res.groups.privilege` + `privilege_id`.
- Preserved the existing AI category, all five security group XML IDs, implied-role hierarchy, ACL IDs, and business/security semantics.
- Hardened static validation and negative mutation coverage so legacy `category_id` on `res.groups` fails before runtime.


## 19.0.2.0.0
- Direct full rebuild of addon #40 from the latest supplied FleetOne composite.
- Preserved original Tracker Unit AI bridge 9/9 and historical ACL ID.
- Added governed feature store, dataset/model registry, calibration/training, scoring, prediction, forecasting, monitoring and explanation evidence.
- Added transparent weighted-risk v1 and rolling-average forecast baseline without external ML dependencies.
- Added enterprise security, UI, reports, Smart Buttons, statusbars, wizards, cron, tests and Hard Gates 0–15.
