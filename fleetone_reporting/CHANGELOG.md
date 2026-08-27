# Changelog

## 19.0.2.0.0

- Direct Full Addon Build for Odoo 19 Community.
- Preserved all active original Tracker Reporting bridge contracts and historical ACL external ID.
- Replaced tutorial/scaffold-only Reporting surface with governed report catalog, executions, immutable analytical facts, saved filters, schedules, fixed KPIs, PDF and CSV output.
- Added 33 fixed cross-domain adapters spanning predecessor FleetOne domains through #35.
- Hardened Tracker Rate Reporting Bridge to authorized idempotent recomputation and added actual-revenue variance aggregation from the Contract-owned bridge.
- Hardened Report Run creation evidence, Report/Schedule lifecycle fields, cross-company Unit/Driver/User relationships, KPI daily snapshot idempotency, and Tracker bridge opt-out/rebuild authorization at the backend.
- Added professional List/Form/Search/Pivot/Graph UX and contextual action/smart/body/One2many buttons.
- Added Odoo 19 `models.Constraint` usage; no legacy `_sql_constraints`.
- Added Enterprise Development Guardrail Hard Gates 0–15, source/predecessor/negative validators, and runtime tests.
- Kept dedicated custom Dashboard ownership for #37 `fleetone_dashboard`; no later-addon dependency introduced.
