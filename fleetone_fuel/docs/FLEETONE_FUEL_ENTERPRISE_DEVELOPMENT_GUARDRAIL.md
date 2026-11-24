


# FleetOne Fuel — Enterprise Development Guardrail

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

PROJECT: FleetOne standalone. ADDON: `fleetone_fuel` #15. TARGET: Odoo 19 Community. AUTHORITATIVE BASELINE: current active FleetOne source; any basename beginning with digit `0` is excluded as backup/history. FUNCTIONAL BLUEPRINT: FleetWise Documentation Version 6. PREDECESSORS: #1–#14 only. CORE247: forbidden. CURRENT VERIFIED STATUS: source/static only until the user's Odoo runtime proves otherwise.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Architecture, ownership, feature depth and acceptance criteria are fixed by this Guardrail. Codex, if explicitly used later, may only implement a bounded proven repair. It may not remove, merge, rename, simplify or move contracts merely to make a test pass.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Every active non-backup model, field, method, XML ID, ACL ID and valid business intent is preserved by default. The original Fuel source is largely scaffold, so active `docs/folder_file_structure.md` is a major contract. Later-owner intents are recorded explicitly rather than silently deleted.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Static syntax or tests do not prove enterprise completeness. Fuel must include FleetWise parity, ownership, data integrity, stock/meter/cost integration, security, professional UI, recovery/import evidence, tests, documentation and runtime boundaries.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

Inventory all active source files, models, extensions, fields, methods, constraints, views, actions, menus, security, wizards, reports, tests and downstream contracts. No source decision is allowed without an ownership disposition.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Keep domain files small enough to understand manually: Fuel Type, Tank, Pump, Ticket, Tank Receipt, Pump Import, Recovery, integrations and settings are separate. Business actions use explicit names instead of generic meta-programming.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Use statusbars only for real workflows. Use smart buttons, body shortcuts and One2many row actions where they reduce operational steps. Forms separate identity, stock/cost, meter/efficiency, validation and audit evidence.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every independently browsed persistent Fuel model is mapped in `FLEETONE_FUEL_UI_UX_MATRIX.md`, including read-only evidence models.

## HARD GATE 8 — SEARCH VIEW WAJIB

Every independently browsed persistent Fuel model has a real Search view with meaningful lookup fields, filters and group-bys. Search `<group>` elements use Odoo 19-safe plain group syntax.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Use `<list>` views with operational columns, optional detail, badges and useful decorations. Read-only evidence is not exposed as generic editable CRUD.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

Buttons, invisible and readonly are usability only. Python guards protect lifecycle/state evidence, stock links, WAC evidence, import batches/lines and recovery evidence. Allowed-company record rules and ACLs must agree with backend authorization.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Use consistent field ordering, naming, small helpers, precise translated errors, Odoo owner terminology and explicit comments for non-obvious ownership/security adaptations. Avoid magical dynamic writes.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain why Odoo Stock is physical authority, why Inventory owns WAC snapshots, why Meter history is not duplicated, why pump imports create Draft tickets only, and why later integrations are deferred.

## HARD GATE 14 — CODEX RETRY LIMIT

One Codex invocation at most when explicitly authorized. At most three bounded source repair/validation cycles inside it. Each cycle inventories all current failures and repairs root causes. After cycle three, stop and report blockers; never loop indefinitely.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`FLEETONE_FUEL_ENTERPRISE_COMPLETENESS_MATRIX.md` records preservation, FleetWise parity, ownership, models, fields, methods, constraints, stock, meter, cost, security, UI, reports, tests, documentation, Odoo 19 source compatibility and runtime truth.

## Fuel-specific ownership rules

- `fleet.vehicle` remains the only Unit master.
- Odoo Stock remains authoritative physical tank quantity.
- `fleetone.inventory.master` owns Part/location stocking policy and average-cost snapshot.
- `fleetone.inventory.transaction` owns immutable inventory evidence.
- `fleetone_meter` owns Unit Meter and Meter Reading history.
- `fleetone_fluid` continues to own non-fuel liquids.
- `fleetone_fuel` owns Fuel Type, Tank, Pump, Fuel Ticket, Pump Interface import, Update Tank/WAC evidence, MPG/GPH and fuel anomalies.
- Purchase/auto-PO remains #18; Alerts #35; cross-domain Reporting #36; external API/provider integration #38; Mobile #39.

## Odoo 19 technical rules

- No legacy `_sql_constraints`; use `models.Constraint` plus Python invariants where SQL NULL behavior is insufficient.
- Use Odoo 19 UoM common-reference compatibility, not removed legacy category assumptions.
- Use `<list>`, modern expression modifiers and safe Search group syntax.
- No public scaffold controller or unauthenticated pump endpoint.
- Source/static success never claims Windows Odoo runtime success.
