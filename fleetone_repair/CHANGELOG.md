# Changelog

## 19.0.2.0.0
- Direct Full Addon Build for FleetOne Repair #22.
- Digit-prefixed backup basenames excluded.
- Tutorial scaffold replaced by real Repair Order owner engine.
- Shared predecessor authorities reused; zero duplicate Repair/Cost/Part/Vendor master engines.
- Odoo 19 `models.Constraint`; zero legacy `_sql_constraints`.
- Enterprise UI, security, reports, tests and hard-gate evidence added.
- Codex not executed.

### Final source-hardening pass
- Reused FleetOne Base RO defaults instead of duplicating System Control fields.
- Added Driver mechanic/rate bridge and Meter posting integration.
- Added valid Pending Issue/Pending Return part states and pending-stock cancellation guards.
- Tax calculation now honors Labor/Parts applicability and tax-inclusive semantics.
- PM/Tickler completion is limited to completed linked Repair Jobs.
- Added standalone Labor and Repair Part enterprise Search/List/Form surfaces.
- Expanded printed RO to all four FleetWise work areas.

- Repair consumption destination is now backend-validated as an active Odoo Inventory/Loss location with company coherence.
- Final docs expanded for Base/Driver/Meter/Inventory/PM/Tickler owner reuse, standalone Labor/Part UX and downstream boundaries.

