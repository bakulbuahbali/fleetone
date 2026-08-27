# Changelog

## 19.0.2.0.0

- Replaced non-functional tutorial scaffold with enterprise Payroll Time implementation.
- Reclaimed Driver #7 `fleetone.driver.time` handoff with all 15 minimum fields and 12 historical methods.
- Added payroll periods, lines, reason codes, immutable productivity snapshots, immutable audit events, controlled import/close/productivity wizards, reports, security, record rules, and predecessor smart navigation.
- Implemented FleetWise Payroll Time versus Repair Labor productivity and Time Tracker reconciliation.
- Preserved active Tracker payroll bridge contract.
- Converted database constraints to Odoo 19 `models.Constraint`.
- Added deterministic source/predecessor/negative guardrails and runtime tests.
