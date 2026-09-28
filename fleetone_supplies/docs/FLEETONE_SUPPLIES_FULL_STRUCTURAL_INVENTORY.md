
# FleetOne Supplies — Full Structural Inventory

## Authoritative baseline

The authoritative implementation baseline is the current active FleetOne export supplied for this build, predecessor owner contracts already completed, and FleetWise Documentation Version 6. Every file whose **basename begins with digit `0`** is excluded as user-declared backup material.

## Original active `fleetone_supplies`

After backup exclusion, the original addon has **12 active files**:

- `README.md`
- `__init__.py`
- `__manifest__.py`
- `controllers/__init__.py`
- `controllers/controllers.py`
- `demo/demo.xml`
- `docs/folder_file_structure.md`
- `models/__init__.py`
- `models/models.py`
- `security/ir.model.access.csv`
- `views/templates.xml`
- `views/views.xml`

The active source has **0 executable Supplies ORM model identities**. Tutorial model/controller/view/demo code is commented. The active manifest and design document are nevertheless meaningful contracts: non-RO employee/vehicle issue, stock picking/moves, Department/analytic tags, chatter/activity, User/Manager/Auditor security, List/Form/Kanban/Search/Pivot/Graph, QWeb Issue Note and tests.

The active ACL CSV has one historical XML ID, `access_fleetone_supplies_fleetone_supplies`, aimed at the nonexistent tutorial model. It is preserved and repointed to the real header User ACL.

## Corrected model identities

### Supplies-owned

- `fleetone.supplies.access.mixin` — abstract backend authorization helper.
- `fleetone.supplies.tx` — header, recipient/source/context/workflow/stock/evidence/navigation owner.
- `fleetone.supplies.tx.line` — Part/quantity/analytic/source-stock/readiness/posting evidence.

### Standard/predecessor extensions

- `res.company` — source, consumption location, default Cost Code and Unit-required policy.
- `res.config.settings` — controlled company setting exposure.
- `stock.picking` — protected link back to Supplies header.
- `stock.move` — protected link back to Supplies line.
- `fleetone.driver` — Supplies count/navigation only; Driver identity remains predecessor-owned.
- `fleet.vehicle` — Supplies count/navigation only; Unit identity remains `fleet.vehicle`.
- `fleetone.part` — Supplies line count/navigation only; Part remains Inventory-owned.

## Data/security/UI/report/test assets

- 4 dedicated Supplies groups under one `res.groups.privilege`;
- 11 ACL rows, including the preserved legacy XML ID and read-only supporting ACLs;
- 4 company/supporting record rules;
- sequence `fleetone.supplies.tx`;
- header List/Search/Kanban/Form;
- line List/Search/Pivot/Graph plus embedded editable Draft list/form;
- inherited Settings, Stock Picking, Driver, Part and Unit views;
- real workflow/statusbar, smart buttons, body buttons and One2many row buttons;
- QWeb Supplies Issue Note;
- 32 prepared post-install test methods;
- deterministic static validator and hard-gate documentation.

## Explicit owner exclusions

- `fleetone_transfer` #16: predecessor/coexisting owner; not called by Supplies.
- `fleetone_purchase` #18: PO/replenishment owner.
- `fleetone_tire` #19: tire lifecycle/inventory specialization owner.
- `fleetone_pm` #20: preventive maintenance owner.
- `fleetone_repair` #22: Repair Order part consumption owner.
- public tutorial controllers/templates: rejected; no FleetWise requirement and unnecessary attack surface.
- duplicate Product/Part/Employee/Unit/Stock ledger: forbidden.

## Final source/static inventory

```text
ORIGINAL_ACTIVE_FILES: 12
ORIGINAL_EXECUTABLE_MODEL_IDENTITIES: 0
ORIGINAL_ACTIVE_ACL_IDS: 1
CORRECTED_MODEL_EXTENSION_IDENTITIES: 10
FIELD_DECLARATIONS: 57
METHOD_DECLARATIONS: 58
ODOO19_MODELS_CONSTRAINTS: 3
LEGACY_SQL_CONSTRAINTS_REMAINING: 0
XML_IDS: 30
ACL_ROWS: 11
TEST_METHOD_COUNT: 32
ORIGINAL_ACTIVE_FEATURE_LOSS: NONE
```

