## 19.0.2.2.0 — 2026-10-13

Batch03 berdasarkan export 20261013-012107; rincian ada pada README_BATCH03_ID.md.

## 19.0.2.0.1 — 2026-10-12 — Runtime Cleanliness R1

release validation metadata; release version; translated index; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


# Changelog

## 19.0.2.0.0

- Direct full corrected rebuild for standalone FleetOne Odoo 19 Community.
- Replaced nonfunctional scaffold with canonical non-fuel Fluid Type, Fluid Ticket and Recovery evidence.
- Added FleetWise-style Tagged/Post Tagged/Posted/Recover semantics.
- Integrated canonical Unit, Component, Meter, Inventory, Stock and Documents predecessor contracts.
- Deferred Fuel Tank/Pump/MPG-GPH/Pump Interface/Update Tank ownership to `fleetone_fuel` #15.
- Deferred Contract engine to `fleetone_contract` #32 and future maintenance/API owner behavior through documented contracts.
- Added backend security, company isolation, professional enterprise UI, reports, cron, tests and deterministic static validation.
- Preserved legacy ACL external ID as a safe compatibility alias.
- Legacy `_sql_constraints`: zero; Odoo 19 `models.Constraint` used instead.
- Added Odoo 19 UoM common-reference compatibility guard; removed legacy `uom.uom.category_id` assumption.


