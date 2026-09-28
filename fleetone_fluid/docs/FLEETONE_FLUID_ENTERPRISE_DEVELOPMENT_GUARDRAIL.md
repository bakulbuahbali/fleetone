
# FleetOne Fluid — Enterprise Development Guardrail

This document is a **hard gate**, not advisory guidance, for `fleetone_fluid` (#14) on Odoo 19 Community. Hard Gate 11 is intentionally absent because the user's canonical list omits it.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

- PROJECT: FleetOne standalone.
- ADDON: `fleetone_fluid`, development order #14.
- TARGET: Odoo 19 Community.
- AUTHORITATIVE BASELINE: latest active user-supplied FleetOne source; every basename starting with digit `0` is backup/history and excluded.
- FUNCTIONAL BLUEPRINT: FleetWise Documentation Version 6 Fluid Tables, adapted to FleetOne's explicit Fluid/Fuel split.
- PREDECESSOR DIRECTION: direct dependencies only on standard Odoo + completed #1-#13 contracts actually used.
- PRESERVATION RULE: active source intent is preserved or explicitly reconciled to a named owner.
- ALLOWED CHANGE: Odoo 19 compatibility, defect repair, ownership reconciliation without loss, backend security, enterprise UI, tests, documentation and human-friendly refactoring.
- FORBIDDEN CHANGE: Core247 coupling; dependency on #15+; duplicate Unit/Meter/Inventory/Documents engines; silently absorbing the Fuel addon; weakening backend controls to make UI/tests pass; false runtime claims.
- CURRENT VERIFIED STATUS: source/static and real Windows Odoo runtime are separate gates.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Architecture, ownership, preservation, dependency direction, workflows and acceptance criteria are fixed before Codex is used. Codex may only be a bounded implementation worker for a proven defect. It may not simplify scope, delete business contracts, invent ownership or launch nested Codex. This direct full corrected build was produced with `CODEX_EXECUTED: NO`.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Inventory every active file/model/field/method/XML-ID/ACL/business-intent contract. The original active addon is a scaffold, but its `folder_file_structure.md` carries explicit intended capability. Each intended capability must finish as implemented here or explicitly assigned to a named later owner. The legacy ACL external ID is preserved as a safe alias rather than silently removed.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Syntax/static/test PASS is evidence only. Completion additionally requires FleetWise parity, correct domain ownership, real workflow semantics, physical-stock consistency, immutable evidence, Meter handoff, multi-company protection, professional operator UX, maintainability and separately proven Odoo runtime.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

`FLEETONE_FLUID_FULL_STRUCTURAL_INVENTORY.md`, `scripts/original_active_contract.json`, preservation and ownership matrices are mandatory evidence. Validation fails closed when required contracts disappear.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Keep Fluid Type, Ticket, Recovery, Stock bridge, Inventory bridge, Unit bridge, Component bridge, Documents bridge, company policy and wizards in focused files. Use clear names, ordinary Odoo ORM and shallow helpers. Avoid giant service frameworks, hidden metaprogramming and opaque dynamic behavior.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Operational Fluid Ticket forms require a real statusbar, lifecycle buttons, contextual ribbons, smart navigation, logical tabs, before/after evidence, Meter analytics, Documents navigation and meaningful body actions. Buttons must call real backend operations; decorative controls are forbidden.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every user-facing model/extension must be accounted for in `FLEETONE_FLUID_UI_UX_MATRIX.md`, including why some extensions need only inherited navigation rather than standalone menus.

## HARD GATE 8 — SEARCH VIEW WAJIB

Every independently browsed persistent Fluid-owned model must have a dedicated useful Odoo 19 Search view. `<group>` inside `<search>` must have no legacy attributes.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Use Odoo 19 `<list>` with operational columns, totals, status badges/decorations and genuine row actions. Posted/history views must emphasize evidence rather than raw CRUD.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

ACLs, company record rules and Python authorization are authoritative. Direct state/evidence manipulation, protected stock links and recovery evidence mutation are rejected in backend methods. UI visibility must never be the sole safeguard.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Prefer explicit business methods, readable validation messages, focused constants/tokens, predictable sections and maintainable standard ORM. A developer must be able to change Fluid policy manually without reverse-engineering a meta-framework.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments/docstrings explain ownership boundaries, FleetWise adaptation, security invariants, compatibility or non-obvious accounting/stock semantics. They must not narrate trivial Python syntax.

## HARD GATE 14 — CODEX RETRY LIMIT

If an actual runtime traceback later proves an addon-owned defect, Codex—if explicitly used—is limited to at most **2 focused implementation attempts**, and at most **1 repetition of the same root cause**. Then STOP with evidence instead of endless retry. Nested Codex is forbidden.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`FLEETONE_FLUID_ENTERPRISE_COMPLETENESS_MATRIX.md` tracks source/static, test-source, real Odoo runtime, upgrade and production acceptance separately. Source PASS can never manufacture Runtime PASS.

