
# FleetOne Supplies — Direct Full Corrected Build Report

## Identity

- Project: FleetOne standalone
- Addon: `fleetone_supplies` (#17)
- Target: Odoo 19 Community
- Version: `19.0.2.0.0`
- Authoritative implementation baseline: current active FleetOne export supplied for this build, excluding every basename beginning with digit `0`
- Addon-local baseline: active original `fleetone_supplies` scaffold/design contract plus all relevant predecessor owner contracts
- Functional blueprint: FleetWise Documentation Version 6, **Supplies Inventory Transaction**
- Published predecessor immediately before this addon: completed `fleetone_transfer` (#16)
- Direct business/API predecessors consumed by this addon: `fleetone_base`, `fleetone_vehicle`, `fleetone_component`, `fleetone_inventory`, `fleetone_driver`, `fleetone_cost`
- Core247 dependency/integration: forbidden / not applicable
- Build mode: **Direct Full Addon Build**
- Codex executed by ChatGPT: **NO**

## Original active source reconciliation

After excluding basenames beginning with `0`, the original addon contains **12 active files**. It contains **0 executable Supplies ORM model identities**: `models/models.py`, controllers, demo records and generic views are commented scaffold. The active manifest and `docs/folder_file_structure.md`, however, define a meaningful business contract: issue inventory Parts to employee/vehicle without Repair Order, create Odoo Stock picking/moves, classify Department/analytic tags, expose List/Form/Search/Kanban/Pivot/Graph, produce an Issue Note, use chatter/activities, apply User/Manager/Auditor security, and provide tests.

The old ACL CSV contains one historical ID, `access_fleetone_supplies_fleetone_supplies`, pointing to the nonexistent tutorial model. That XML ID is preserved but safely repointed to the real `fleetone.supplies.tx` User ACL. Commented public tutorial routes/templates are rejected with reason because they provide no FleetWise business capability and would add unnecessary public attack surface.

## Enterprise implementation result

The corrected owner engine contains `fleetone.supplies.tx` and `fleetone.supplies.tx.line`. FleetWise's three-step flow becomes: select active FleetOne Employee/Driver + FleetOne Inventory source, select Parts/quantities, then post the Supplies Issue. The optional Unit remains operational context; no Repair Order is created.

Odoo Stock is the physical quantity authority. Supplies creates controlled `stock.picking` / `stock.move` evidence from the FleetOne-enabled internal source to a configured Inventory/Loss consumption location and never mutates `stock.quant` directly. Posting appends immutable `fleetone.inventory.transaction` evidence through Inventory's protected owner API with `transaction_type="supplies"`, negative business quantity, before/after source quantity, captured source average cost, Unit context and stock evidence links.

A Supplies issue preserves source weighted-average unit cost because consumption reduces quantity/value at the existing unit basis; it does not invent a second valuation engine. Readiness snapshots are explicitly cleared when Draft Part/quantity/source context changes or when the document is reset, preventing stale availability evidence from being reused.

Dedicated Supplies Viewer/User/Auditor/Manager roles sit above the established Inventory roles. This prevents a generic Inventory User from automatically receiving employee-issue authority. ACLs, company record rules, module-private workflow capabilities and backend action checks remain authoritative; UI groups/readonly/invisible are convenience only.

Professional UI includes List, Search, Kanban and Form for the header; List, Search, Pivot and Graph analysis for lines; real workflow/statusbar actions; five header smart buttons; posted body actions; One2many row navigation; smart navigation on Driver, Part and Unit masters; Stock Picking back-navigation; Settings integration; chatter; and a QWeb Supplies Issue Note.

`fleetone_transfer` #16 is a completed predecessor but is intentionally **not a direct dependency** because Supplies does not call Transfer-owned APIs. Both addons integrate through the canonical `fleetone_inventory` and Odoo Stock contracts. This avoids artificial coupling while respecting predecessor-only dependency direction.

## Objective source/static evidence

- Original active addon files after backup exclusion: **12**
- Original executable Supplies model identities: **0**
- Original historical ACL IDs: **1**
- Corrected model/extension identities: **10**
- Corrected field declarations: **57**
- Corrected method declarations: **58**
- Odoo 19 `models.Constraint` declarations: **3**
- Legacy `_sql_constraints` remaining: **0**
- Loaded XML IDs: **30**
- ACL rows: **11**
- Prepared Odoo test methods: **32**
- Header List/Search/Kanban/Form: **present**
- Line List/Search/Pivot/Graph: **present**
- Digit-prefixed production artifacts: **0**
- Core247 dependencies: **0**
- Later-addon dependencies (#18+): **0**

## Canonical hard-gate status

```text
PROJECT_IDENTITY_PREFLIGHT: PASS
HARD_GATE_0: PASS
HARD_GATE_1: PASS
HARD_GATE_2: PASS
HARD_GATE_3: PASS
HARD_GATE_4: PASS
HARD_GATE_5: PASS
HARD_GATE_6: PASS
HARD_GATE_7: PASS
HARD_GATE_8: PASS
HARD_GATE_9: PASS
HARD_GATE_10: PASS
HARD_GATE_12: PASS
HARD_GATE_13: PASS
HARD_GATE_14: PASS
HARD_GATE_15: PASS
ORIGINAL_ACTIVE_FILES: 12
ORIGINAL_EXECUTABLE_MODEL_IDENTITIES: 0
ORIGINAL_ACTIVE_ACL_IDS: 1
ORIGINAL_ACTIVE_FEATURE_LOSS: NONE
CORRECTED_MODEL_EXTENSION_IDENTITIES: 10
ODOO19_MODELS_CONSTRAINTS: 3
LEGACY_SQL_CONSTRAINTS_REMAINING: 0
TEST_METHOD_COUNT: 32
CORE247_DEPENDENCY: FORBIDDEN
CORE247_INTEGRATION: NOT_APPLICABLE
LATER_ADDON_DEPENDENCY_GATE: PASS
CODEX_EXECUTED: NO
RUNTIME_EXECUTED: NO
WINDOWS_ODOO_INSTALL_VALIDATED: NO
SOURCE_STATIC_VALIDATION: PASS
SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES
```

## Runtime boundary

The status above proves source/static completion only. Fresh install, upgrade, tagged Odoo tests, Stock reservation/posting, QWeb rendering, permissions and production acceptance must still be executed on the user's actual Odoo 19 environment. No runtime PASS is claimed here.

