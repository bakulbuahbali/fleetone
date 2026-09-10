# Changelog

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
