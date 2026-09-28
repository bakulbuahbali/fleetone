
# Changelog

## 19.0.2.0.0

- Rebuilt addon #16 as the authoritative FleetWise Transfer Inventory Transaction owner.
- Integrated directly with FleetOne Inventory Part, Inventory Master, Stock, and immutable transaction ledger contracts.
- Added source availability validation, all-at-once Odoo internal transfer posting, and destination weighted-average-cost calculation.
- Added professional list/search/form/statusbar/smart-button/One2many row-button UI and QWeb transfer evidence report.
- Preserved active Tracker transfer bridge APIs without conflating inventory movement with Unit Tracker movement.
- Replaced the unsafe legacy ACL contract and added multi-company rules.
- Uses Odoo 19 `models.Constraint`; no legacy `_sql_constraints` remain.
- Added Enterprise Development Guardrail, structural/preservation evidence, static validator, and post-install tests.

