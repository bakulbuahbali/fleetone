# Changelog

## 19.0.2.0.1 — 2026-10-12 — Runtime Cleanliness R1

release validation metadata; release version; unique field labels; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.2.0.0

- Rebuilt FleetOne addon #30 from the latest supplied composite, excluding every basename beginning with digit `0`.
- Reclaimed Tracker #11's Tool Inventory handoff: 46/46 owner-safe fields plus 38/38 methods.
- Preserved the three #31-owned relation names as downstream contracts instead of introducing fake or reverse-dependent relations.
- Reclaimed Tracker's complete `hr.employee` Tool bridge: 14/14 fields and 30/30 methods.
- Added governed serialized-asset lifecycle, storage movement, inspection, calibration, physical count and immutable audit events.
- Added professional statusbar/action/smart/body/One2many UI, analytical views and QWeb reports.
- Replaced legacy SQL-constraint patterns with Odoo 19 `models.Constraint`.
- Added Hard Gate 0–15 documentation, deterministic static/predecessor/negative validation and prepared runtime tests.
