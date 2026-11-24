

# FleetOne Driver — Enterprise Development Guardrail

## Mission

Build `fleetone_driver` as addon **#7** of standalone FleetOne on Odoo 19 Community.

Authoritative boundaries:

- PROJECT: FleetOne
- ADDON: `fleetone_driver`
- AUTHORITATIVE IMPLEMENTATION BASELINE: active source from the supplied full FleetOne export
- BACKUP RULE: any file whose **basename begins with `0`** is excluded from the corrected addon and is not implementation evidence
- FUNCTIONAL BLUEPRINT: FleetWise Documentation Version 6, especially Employee Forms / Employee Master
- PREDECESSORS: `fleetone_base`, `fleetone_security`, `fleetone_vendor`, `fleetone_cost`, `fleetone_vehicle`, `fleetone_component`
- DIRECT DEPENDENCIES: only predecessors actually needed by Driver
- LATER ADDON DEPENDENCY: FORBIDDEN
- CORE247 DEPENDENCY / INTEGRATION: FORBIDDEN / NOT APPLICABLE
- RUNTIME STATUS: must be proven separately on the user's Odoo environment
- IMPLEMENTATION MODE: Direct Full Addon Build; Codex is not required for initial architecture/build

The numbering below follows the user's exact list. **Hard Gate 11 is intentionally not invented.**

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

Before implementation, establish PROJECT, ADDON, authoritative baseline, preservation rule, allowed change, forbidden change, and current verified status. Stop instead of guessing when identity is ambiguous.

Allowed change: Odoo 19 compatibility, defect repair, security hardening, enterprise UI completion, no-loss human-friendly refactoring, explicit ownership reconciliation, tests, validation, and documentation.

Forbidden change: silent feature deletion; parallel Employee/Driver/Unit engines; reverse dependency on later FleetOne addons; Core247 coupling; UI-only security; false runtime claims.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Codex may only be a bounded implementation worker after architecture, ownership, preservation, and acceptance criteria are fixed. Codex may not decide that original entities are unnecessary, redesign FleetOne, simplify away business features, introduce a parallel master, or launch nested Codex.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Preservation is fail-closed. Inventory every active model/extension/abstract/transient, field, method, XML ID, ACL ID, action, menu, view, security rule/group, sequence, report, wizard, and downstream helper.

For entities whose canonical owner is a later addon, do not duplicate the engine in Driver. Record a `MOVE_TO_NAMED_OWNER` or `DEFER_WITH_CONTRACT` decision in the Master Model Registry, preserve the original contract snapshot, and require reconciliation when that named owner is built.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

A green test suite is evidence, not completion. Driver completion also requires FleetWise semantics, data integrity, lifecycle evidence, no duplicate ownership, security, professional UI, downstream contracts, human-friendly code, documentation, source validation, and separate runtime acceptance.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

Maintain `docs/FLEETONE_DRIVER_FULL_STRUCTURAL_INVENTORY.md` plus `scripts/original_contract_snapshot.json`. Every original active identity must be either preserved here or explicitly reconciled to a named owner.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Use focused files by responsibility: Driver Master, lifecycle history, structured notes, HR bridge, Contact bridge, Unit bridge, rule helper, wizard, security, views, tests, scripts, docs. Avoid meta-frameworks and unnecessary abstraction.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

The Driver form must support real operational work: real lifecycle statusbar; meaningful lifecycle actions; identity/organization sections; mechanic billing role; employment/emergency information; current Unit navigation; structured notes; immutable lifecycle history; audit access; chatter.

Action buttons, statusbar, smart buttons, body buttons, and One2many row buttons are added only when backed by a real operation.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every user-facing Driver-owned model/extension is documented in `docs/FLEETONE_DRIVER_UI_UX_MATRIX.md`. API-only helper models are explicitly marked non-browsable.

## HARD GATE 8 — SEARCH VIEW WAJIB

Every independently browsed persistent Driver-owned model has a useful search view. Driver Master, Structured Notes, and Lifecycle History each have explicit search views with operational filters/grouping.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Use Odoo 19 `<list>` views with operational columns, meaningful badges/decorations, optional detail columns, safe inline editing only where appropriate, and row actions only for real workflows.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

ACLs, company record rules, backend method authorization, lifecycle services, and immutable history are authoritative. Hiding a button is not security. Driver status changes and identity-rebinding are manager-controlled in Python. Lifecycle history cannot be directly created/edited/deleted by ordinary users.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Prefer direct ORM code, explicit business method names, shallow helpers, predictable sections, stable XML IDs, readable validation messages, and maintainable XML structure.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain ownership, business reason, security boundary, compatibility decision, or downstream contract. Remove generated comments that only restate syntax.

## HARD GATE 14 — CODEX RETRY LIMIT

Any future Codex defect repair is limited to **3 bounded repair cycles**. Each cycle must start from a proven defect/root cause, modify only the authorized addon, rerun relevant validation, and stop after cycle 3 with blockers if still failing. No nested Codex and no manufactured PASS markers.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`docs/FLEETONE_DRIVER_ENTERPRISE_COMPLETENESS_MATRIX.md` separately tracks preservation, FleetWise parity, data/security/UI, tests, static validation, install, upgrade, runtime, and production acceptance. **Source/static PASS never means runtime PASS.**



