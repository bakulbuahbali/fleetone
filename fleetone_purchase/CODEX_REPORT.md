
# FleetOne Purchase — Source Completion Report

## Identity

- Project: FleetOne
- Addon: `fleetone_purchase` (#18)
- Target: Odoo 19 Community
- Functional blueprint: FleetWise Documentation Version 6
- Baseline: active supplied FleetOne source, excluding any file whose basename starts with `0`
- Architecture: standalone FleetOne; no Core247 coupling
- Build mode: Direct Full Addon Build
- Codex: **not executed**; reserved only for bounded evidence-driven runtime repair

## Enterprise implementation result

The corrected addon does **not** create a new FleetOne PO table. Standard Odoo `purchase.order`, `purchase.order.line`, `stock.picking`, `stock.move`, `product.supplierinfo` and Vendor Bills remain authoritative. FleetOne adds the FleetWise business semantics and evidence needed by the fleet domain.

FleetWise Issue PO is mapped to Odoo confirmation/approval. A FleetOne managed Draft can be saved while incomplete, but Issue/Approve is fail-closed until a qualified Parts Supplier, enabled FleetOne receipt location and valid unique Part lines exist. Odoo's native one-step/two-step approval decision is preserved: one-step confirmation can be performed by a FleetOne Purchase User, while a document already in `To Approve` requires a FleetOne Purchase Manager. Once issued, the commercial identity, printable commitment and lines are immutable. Issuing creates/uses Odoo receipt planning but **does not receive inventory**.

FleetWise Receive PO is mapped to the Odoo incoming Picking. Receipt freight, receipt manager evidence, actual received quantity and actual receipt unit cost are captured at the receipt. The default receipt cost starts from Odoo 19's discounted PO unit price, while the receiving user may still enter a different actual receipt cost as FleetWise permits. Before-cost/quantity evidence is snapshotted before physical completion. After a Stock Move is Done, FleetOne uses Inventory #13's protected owner APIs to update the location operational weighted-average cost and append immutable `fleetone.inventory.transaction` evidence with `transaction_type='purchase'`. Partial/backorder receipts are therefore supported without falsifying ordered quantities.

FleetWise Automated PO reads Inventory Master's existing low-stock signal. The buyer chooses location/vendor, can select or deselect Parts and edit order quantities, then creates either a Draft Odoo PO or the predecessor Inventory Quick Receive workflow. Purchase does not duplicate low-stock calculation or Quick Receive.

Dedicated Purchase Viewer/User/Auditor/Manager privileges, company rules, backend role checks, immutable evidence fields and capability tokens make UI visibility non-authoritative. A generic Odoo Purchase User cannot silently convert or commercially edit a FleetOne-governed document without the FleetOne Purchase role. FleetOne supplier metadata is manager-maintained even when standard Odoo SupplierInfo permissions are broader.

Professional UI includes a clear FleetOne commercial total including PO freight, Purchase Order List/Search/Kanban/Form, FleetOne lifecycle statusbar, real header workflow actions, smart navigation to Receipts/Inventory Transactions/Vendor History/Vendor/Location Stock/Vendor Returns/Vendor Bills, body duplicate/print actions, Part One2many row actions, Receive PO actions/evidence on the Odoo Picking form, Purchase line List/Search/Pivot/Graph analysis, Vendor Price List/Search/Form, Part smart buttons, company settings, Automated PO row actions, and three QWeb reports.

## Objective source/static evidence

- Original file blocks: **14**
- Ignored basename-0 backups: **2**
- Original active files: **12**
- Original executable Purchase model identities: **0**
- Original active ACL external IDs: **1**
- Corrected model/extension identities: **12**
- Field declarations: **88**
- Method declarations: **103**
- Odoo 19 `models.Constraint`: **9**
- Legacy `_sql_constraints`: **0**
- XML IDs: **55**
- ACL rows: **14**
- Prepared test methods: **33**
- Root enterprise views: 4 List / 4 Search / 4 Form / 1 Kanban / 1 Pivot / 1 Graph
- Core247 dependencies: **0**
- Later FleetOne addon dependencies (#19+): **0**
- Digit-prefixed production files: **0**

## Runtime boundary

No Windows Odoo service, PostgreSQL database, fresh install, upgrade, stock receipt, permissions test or module test suite was executed by ChatGPT while producing this artifact. Static/source success must not be presented as runtime completion.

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
ORIGINAL_EXECUTABLE_PURCHASE_MODEL_IDENTITIES: 0
ORIGINAL_ACTIVE_ACL_IDS: 1
ORIGINAL_ACTIVE_FEATURE_LOSS: NONE
LEGACY_SQL_CONSTRAINTS_REMAINING: 0
CORE247_DEPENDENCY: FORBIDDEN
LATER_ADDON_DEPENDENCY_GATE: PASS
ODOO19_ONE_STEP_APPROVAL_COMPATIBILITY_GATE: PASS
NET_VENDOR_COST_BASIS_GATE: PASS
ISSUED_PO_IMMUTABILITY_GATE: PASS
CODEX_EXECUTED: NO
RUNTIME_EXECUTED: NO
WINDOWS_ODOO_INSTALL_VALIDATED: NO
SOURCE_STATIC_VALIDATION: PASS
SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES
```

