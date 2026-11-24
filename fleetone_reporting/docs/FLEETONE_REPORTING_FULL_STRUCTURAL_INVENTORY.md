
# FleetOne Reporting — Full Structural Inventory

## Authoritative baseline reconciliation

The latest supplied FleetOne composite is `fleetone(20260826-042353).md` (SHA256 `fee8a1b525eb2117844a8b658ff170c12becb8d8528b5b75e000d6072bd90757`). The original `fleetone_reporting` folder exposes at least 15 non-digit active files after excluding the user-declared digit-prefixed backups such as `00__manifest__.py` and `models/00__init__.py`. The executable preservation surface is the Tracker History reporting extension, Tracker Unit reporting payload, Tracker Rate Reporting Bridge, and historical ACL XML ID; the non-digit design document supplies enterprise reporting intent.

## Owned persistent models

1. `fleetone.reporting.report` — fixed-code report catalog and governed Draft/Active/Retired lifecycle.
2. `fleetone.reporting.run` — governed execution header, filters, totals, PDF/CSV actions and execution evidence.
3. `fleetone.reporting.line` — immutable normalized analytical fact with secured source lineage/drill-down.
4. `fleetone.reporting.saved.filter` — reusable user/company report scope.
5. `fleetone.reporting.schedule` — daily/weekly/monthly governed report scheduling and run history.
6. `fleetone.reporting.kpi` — 15 fixed KPI source definitions with target policy.
7. `fleetone.reporting.kpi.snapshot` — immutable one-per-KPI/company/day historical KPI evidence.
8. `fleetone.tracker.rate.report.bridge` — preserved original bridge owner, hardened to authorized idempotent rebuild.

## Owned transient models

1. `fleetone.reporting.run.wizard`
2. `fleetone.reporting.kpi.refresh.wizard`
3. `fleetone.reporting.schedule.wizard`

## Predecessor / standard extensions

- `fleetone.tracker.history`: exact three original Reporting fields, four original methods and seven Reporting payload additions; Manager-only bridge opt-out and Analyst-authorized manual refresh.
- `fleetone.tracker.unit`: exact original nine-key Reporting payload.
- `fleet.vehicle`: Reporting Run count and smart navigation only.
- `res.config.settings`: Reporting defaults with real runtime consumers.
- `fleetone.reporting.run`: three focused adapter files extend the owned Run model; this is not new model ownership.

## Analytical owners consumed

The 33 fixed adapters consume established owner evidence from Cost, Unit, Component, Driver, License/Certification, Documents, Tracker, Meter, Inventory, Fluid, Fuel, Transfer, Supplies, Purchase, Tire, PM, Tickler, Repair, Workshop, Maintenance History, Recall, Assignment, Trip, Payroll Productivity, Violation, Tool Inventory/Assignment, Vendor, Contract, Insurance, Compliance, and Alerts. Direct adapter domain/date/order fields are statically reconciled against the latest supplied predecessor composite.

## UX / data / security / report assets

The source contains five Reporting roles, ACLs and multi-company rules; sequences; 33 Report Catalog definitions; 15 KPI definitions; KPI and Schedule crons; dedicated Search/List/Form views for all eight persistent models; Pivot/Graph for Run, Line, KPI Snapshot and Tracker Revenue Bridge; three modal wizards; inherited Tracker/Unit/Settings UI; 55 object buttons; four checked inline analytical/history containers; QWeb PDF report; native CSV export; documentation matrices; three deterministic validators; and 110 prepared Odoo runtime tests.

## Final source/static inventory

Deterministic source validation records **74 source files excluding the three generated validation-evidence text files**, including **33 Python**, **22 XML**, and **1 CSV** file. With the three final validation evidence files packaged, the addon contains **77 files** before ZIP directory entries. There are **8 persistent models**, **3 transient models**, **33 report adapter types**, **15 KPI source types**, **115 XML IDs**, and **110 prepared Odoo test methods**.

No digit-prefixed backup, Python cache/bytecode, later-addon dependency, Core247 dependency, legacy `_sql_constraints`, Odoo 19 `<tree>` view, unsafe ORM multiple base, duplicate XML ID, or >63-byte explicit Many2many relation is permitted in the final package.


