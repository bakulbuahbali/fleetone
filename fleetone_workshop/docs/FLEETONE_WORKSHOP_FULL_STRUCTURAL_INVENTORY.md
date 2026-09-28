# FleetOne Workshop — Full Structural Inventory

## Original active baseline

Latest attached Workshop block contains 14 files total. Basenames `00__manifest__.py` and `models/00__init__.py` are user backups and are excluded, leaving **12 active files**. Those active files are mostly Odoo tutorial scaffold: commented controller/model/demo/views plus a generic ACL aimed at a nonexistent tutorial model. `docs/folder_file_structure.md` is the meaningful design-intent document.

### Preservation decisions

| Original active item | Decision | Final treatment |
|---|---|---|
| `README.md` | REWRITE | Workshop #23 owner/runtime contract documented. |
| `__init__.py`, `__manifest__.py` | REWRITE | Odoo 19 direct dependency and load graph. |
| commented controller/tutorial | REJECT_WITH_REASON | No business behavior; no public portal is invented. |
| commented `models/models.py` tutorial | REJECT_WITH_REASON | No business model existed. |
| generic tutorial ACL | KEEP_AND_HARDEN | Historical XML ID `access_fleetone_workshop_fleetone_workshop` preserved on real Workshop Order/Planner with unlink denied; dedicated privilege hierarchy and company rules added. |
| commented demo/views/templates | REWRITE | Enterprise Odoo 19 operational UI; no tutorial object retained. |
| `docs/folder_file_structure.md` | KEEP_INTENT_AND_RECONCILE | Resources, assignments, timesheet, parts, estimates, QA, reports mapped to owner-safe final design. |

## Final owned models

`fleetone.workshop.site`, `.bay`, `.shift`, `.skill`, `.team`, `.order`, `.assignment`, `.time.entry`, `.part.request`, `.part.request.line`, `.estimate`, `.qa.item`, `.qa.check`, `.event`.

## Final extensions

`fleetone.repair.order`, `fleetone.repair.job`, `fleet.vehicle`, `fleetone.driver`, `maintenance.equipment`, `maintenance.request`, `res.company`, `res.config.settings`.

## Transient models

`fleetone.workshop.assign.wizard`, `fleetone.workshop.complete.wizard`.

## Named-owner boundary decisions from original folder intent

- Parallel Workshop Repair/Work Order header/jobs/parts: **MERGE_WITHOUT_LOSS into `fleetone_repair` canonical owner**; Workshop uses one-to-one execution order and assignments.
- Stock moves / Goods Issue / Return: **REUSE Repair + Odoo Stock authority**; Workshop Part Request is demand staging only.
- Invoice/billing: **DEFER to Odoo Accounting/future finance owner**; Workshop Estimate is not an invoice.
- Purchasing: already predecessor domain; no new purchase orchestration is duplicated.
- Maintenance History: **DEFER_WITH_CONTRACT to addon #24**.
- Odoo Maintenance bridge: **MOVE_TO_NAMED_OWNER fulfilled here**, preserving legacy field/method names.

Feature-level reconciliation is recorded in `FLEETONE_WORKSHOP_FEATURE_PRESERVATION_MATRIX.md`.

