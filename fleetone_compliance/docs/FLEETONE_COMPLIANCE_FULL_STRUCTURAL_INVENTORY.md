# FleetOne Compliance — Full Structural Inventory

## Identity / source boundary

- Addon: `fleetone_compliance` — FleetOne #34.
- Target: Odoo 19 Community, FleetOne standalone.
- Dependencies: Odoo standard plus relevant FleetOne predecessors only.
- Later dependencies #35–#40: **0**.
- Core247 dependencies: **0**.
- Digit-prefixed basenames shipped: **0**.
- Legacy `_sql_constraints`: **0**.

## Owned persistent models

1. `fleetone.compliance.category` — shared/company category and criticality master.
2. `fleetone.compliance.requirement` — target/evidence/review policy master.
3. `fleetone.compliance.checklist` — explicit per-requirement audit check library.
4. `fleetone.compliance.task` — target-bound compliance requirement lifecycle.
5. `fleetone.compliance.audit` — governed audit header, scope, team and score.
6. `fleetone.compliance.audit.line` — per-check evidence/result row and row actions.
7. `fleetone.compliance.violation` — Compliance Finding/non-conformity lifecycle.
8. `fleetone.compliance.incident` — compliance/safety incident provenance lifecycle.
9. `fleetone.compliance.policy` — versioned internal Policy/SOP governance.
10. `fleetone.compliance.certification` — formal Compliance Certificate lifecycle.
11. `fleetone.compliance.event` — immutable workflow/evidence ledger.

## Owned transient models

1. `fleetone.compliance.assign.requirements.wizard`.
2. `fleetone.compliance.schedule.audit.wizard`.
3. `fleetone.compliance.bulk.update.wizard`.
4. `fleetone.compliance.import.template.wizard`.
5. `fleetone.compliance.reason.wizard`.

## Predecessor extensions

- `fleet.vehicle` — compliance counts, score/state, Tasks/Findings navigation, assignment wizard.
- `fleetone.driver` — Driver compliance summary/navigation without taking qualification ownership.
- `hr.employee` — Employee compliance summary/navigation from the original structural intent.
- `fleetone.tracker.unit` — exact seven-key bridge preserved plus additive compliance summary.
- `fleetone.contract` — Compliance Task navigation.
- `fleetone.insurance.policy` — Compliance Task navigation.
- `fleetone.repair.order` — Compliance Incident navigation/reporting.
- `res.config.settings` — consumed default due/audit planning settings plus scheduled auto-evaluation switch.

## Operational assets

- sequences for Tasks, Audits, Findings, Incidents, Policies and Certificates;
- baseline non-jurisdiction-specific Categories/Requirements/Checklist Items;
- due-review activity and two daily crons;
- dedicated Search/List/Form views for all 11 persistent models;
- analytical/operational Kanban, Calendar, Pivot and Graph views where justified;
- header actions/statusbars, smart buttons, body buttons and Audit One2many row actions;
- five modal wizards;
- two QWeb reports;
- five-role security hierarchy, ACLs and company rules;
- deterministic source/predecessor/negative validators;
- prepared Odoo post-install tests.

Final numeric source inventory is recorded in `SOURCE_STATIC_VALIDATION.txt` at packaging.

