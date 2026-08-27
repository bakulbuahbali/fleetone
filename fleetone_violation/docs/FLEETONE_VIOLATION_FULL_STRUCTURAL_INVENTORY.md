# FleetOne Violation — Full Structural Inventory

## Baseline disposition

The active #29 source had one meaningful but unimported `models/driver_violation.py`, one active Tracker bridge, and one useful enterprise folder-design document. The rest was tutorial scaffold: base-only manifest, commented public controller/model/views/templates/demo, and a generic tutorial ACL. Every digit-prefixed basename is excluded.

## Owned persistent models

1. `fleetone.violation.category`
2. `fleetone.violation.code`
3. `fleetone.violation.stage`
4. `fleetone.driver.violation`
5. `fleetone.driver.violation.line`
6. `fleetone.violation.appeal`
7. `fleetone.violation.settlement`
8. `fleetone.violation.point.ledger`
9. `fleetone.violation.event`

## Owned transient models

1. `fleetone.violation.appeal.wizard`
2. `fleetone.violation.settle.wizard`
3. `fleetone.violation.bulk.action.wizard`
4. `fleetone.violation.reassign.wizard`

## Predecessor extensions

Driver, HR Employee, Unit, Assignment, Trip, Payroll Period and Tracker Unit receive navigation/metrics/reference bridges only. `res.config.settings` exposes small policy defaults. No predecessor lifecycle owner is replaced.

## Assets

Six violation roles plus privilege, ACLs, company rules, 3 sequences, stage/category/code seed data, follow-up activity + cron, Search/List/Form views for all browsed models, main Kanban/Calendar/Pivot/Graph, detail Pivot/Graph, predecessor smart buttons, 4 modal workflows, settings, 2 QWeb reports, source/predecessor validators, negative guardrail evidence, and prepared Odoo tests. Final machine counts are recorded in `SOURCE_STATIC_VALIDATION.txt`.
