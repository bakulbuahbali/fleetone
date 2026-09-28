# FleetOne Inventory — Enterprise Development Guardrail

This document is a fail-closed hard gate for every change to `fleetone_inventory`.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

- PROJECT: FleetOne standalone.
- ADDON: `fleetone_inventory`, addon #13.
- TARGET: Odoo 19 Community.
- AUTHORITATIVE BASELINE: current active user-supplied FleetOne source, excluding every basename beginning with digit `0`.
- FUNCTIONAL BLUEPRINT: FleetWise Documentation Version 6, especially Inventory Module pages 84–103.
- COMPLETED PREDECESSORS: addons #1–#12, including `fleetone_component` stock-move bridge and `fleetone_meter` downstream contract.
- PRESERVATION RULE: no active business intent disappears silently; each concept is kept, hardened, merged, or assigned to its published later owner.
- FORBIDDEN: Core247 dependency, second stock engine, second Unit master, later-addon dependency, direct accounting valuation engine, digit-0 backup packaging.
- VERIFIED STATUS: source/static only until real Windows Odoo runtime evidence exists.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Architecture, model ownership, preservation and acceptance criteria are decided before implementation. Codex may only be a bounded implementation worker after a proven runtime defect. It may not simplify away models, features, security or downstream contracts.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

The active original addon is mainly scaffold/documented intent. Its meaningful Part Master, Inventory Master, Bin/Shelf, Quick Receive, Adjustment, Return, Supplies, Transfer, Automated PO, history and integration intentions are all formally accounted. Transfer/Supplies/Purchase execution is deferred to the named later owners rather than silently discarded.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Static checks and tests are evidence, not completion. Completion also requires real install/upgrade, Odoo workflow/security smoke and business acceptance.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

Inventory files, imports, models, fields, methods, constraints, security, views, actions, menus, cron, reports, stock bridges, tests and downstream contracts before any ownership change.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Separate Part, Bin, Inventory Master, Adjustment, Quick Receive, Return, Transaction ledger, stock/product/company extensions and shared document workflow. Keep business rules close to their owner and avoid giant magic files.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Operational forms use semantic headers/statusbars, primary actions, smart navigation, clear identity, stock evidence, commercial snapshots, before/after audit evidence and concise business help.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every independently browsed persistent model has an explicit List/Search/Form/Action decision. Extensions have deliberate inherited/standalone navigation decisions.

## HARD GATE 8 — SEARCH VIEW WAJIB

Every independently browsed primary model has a dedicated search view. Search domains may not depend on unsearchable computed fields. `is_low_stock` has an explicit search method.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Lists expose identifiers, location/supplier, workflow state, stock levels, cost/evidence where authorized, and useful decorations rather than bare technical columns.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

ACLs, record rules and backend guards are authoritative. Hidden/read-only buttons never grant permission. Controlled ledger/snapshot/state writes require private in-process capability objects.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Use descriptive classes/methods, small helpers, constants near their owner, standard Odoo APIs, modern `models.Constraint`, explicit validation errors and stable public owner services. No obscure metaprogramming for ordinary business behavior.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain ownership, Odoo/FleetWise adaptation, security reasons and downstream deferral. Do not narrate obvious Python/XML syntax.

## HARD GATE 14 — CODEX RETRY LIMIT

Direct Full Addon Build is authoritative. If later runtime evidence requires Codex, one outer invocation may perform at most three bounded root-cause repair/validation cycles. It may never restart architecture or launch another Codex process.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`docs/FLEETONE_INVENTORY_ENTERPRISE_COMPLETENESS_MATRIX.md` must distinguish source completeness, runtime readiness and actual runtime validation. Never label the addon frozen/final merely because static gates pass.

> Hard Gate 11 is intentionally absent because the user's permanent numbering omits it.

