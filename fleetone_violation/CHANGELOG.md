# Changelog

## 19.0.2.0.1 — 2026-10-12 — Runtime Cleanliness R1

release validation metadata; release version; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.2.0.0

- Direct Full Addon Build for FleetOne addon #29.
- Excluded every digit-prefixed basename and removed tutorial controller/demo/template scaffold from production output.
- Reclaimed Driver #7 violation handoff without loss: event 11/11 fields + 8/8 methods; detail 10/10 fields + 2/2 methods.
- Preserved active Tracker violation bridge.
- Replaced legacy `_sql_constraints` with Odoo 19 `models.Constraint` and PostgreSQL identifier hard gates.
- Added FleetWise Violation Code/Category, protected workflow, points, appeals, operational settlements, immutable events, follow-up cron, Trip/Assignment/Tracker/Payroll references, enterprise UI, security, reports, validators, and prepared runtime tests.
- No accounting or payroll posting ownership introduced.
- Codex not executed.
