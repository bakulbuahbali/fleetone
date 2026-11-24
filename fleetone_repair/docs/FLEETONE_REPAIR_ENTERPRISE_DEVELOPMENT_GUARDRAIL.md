

# FleetOne Repair — Enterprise Development Guardrail

This document is a **hard gate**, not optional guidance. Syntax PASS, XML PASS, static
PASS, or isolated test PASS cannot override failed preservation, business, security,
UI/UX, owner-contract or runtime gates. The user's numbering intentionally skips
Hard Gate 11; **no Hard Gate 11 is invented**.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

- PROJECT: FleetOne standalone.
- ADDON: `fleetone_repair` #22.
- TARGET: Odoo 19 Community.
- AUTHORITATIVE BASELINE: latest active FleetOne source supplied by the user.
- FUNCTIONAL BLUEPRINT: FleetWise Documentation Version 6, especially Repair Order
  pages 55–74 plus shared Repair Code/PM/Inventory contracts.
- BACKUP EXCLUSION: every file whose basename begins with digit `0`.
- PREDECESSOR LIMIT: only addons #1–#21 may be consumed.
- PUBLISHED OWNER: Repair Order header/jobs/labor/vendor/parts and Repair-specific
  immutable evidence.
- PRESERVATION RULE: no valid active model, field, method, XML/ACL ID, API, or meaningful
  business intent may silently disappear.
- ALLOWED CHANGE: Odoo 19 adaptation, no-loss completion, security/data hardening,
  professional UI/report/test/documentation work, readable refactoring.
- FORBIDDEN CHANGE: Core247 coupling; #23+ dependency; second Unit/Part/Vendor/Repair-Code/
  Meter/PM/Tickler/Stock authority; direct `stock.quant` mutation; false runtime claims.
- CURRENT VERIFIED STATUS: source/static validation only until real Windows Odoo evidence exists.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Codex is a **bounded implementation worker only**: not architect, not simplifier, and not
an autonomous retry engine. Architecture, model ownership, dependency direction, feature
depth, security boundary, UI/UX and acceptance criteria are fixed before Codex can act.
Codex may never delete or weaken valid functionality merely to obtain a green result. This
Direct Full Addon Build was produced with `CODEX_EXECUTED: NO`.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

The active original `_prepare_repair_bridge_payload()` on `fleetone.tracker.unit` is
preserved **exactly**. The active Repair design intent is accounted for: General Info,
Repair Codes, Labor/Vendor, Parts, Due PM, Due Tickler, Close/Reopen, RO Part Transaction,
RO Update Logging, Unit/Vendor/Inventory integration and reports. Tutorial placeholders are
not treated as business functionality and are rejected only with documented reasons.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Completion requires correct FleetWise semantics, owner reuse, data integrity, workflow,
security, Odoo Stock authority, immutable evidence, professional UX, reports, tests,
documentation and actual runtime acceptance. A green static/test result alone is insufficient.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

`FLEETONE_REPAIR_FULL_STRUCTURAL_INVENTORY.md` inventories the active baseline, final
owners/extensions/transients, dependency boundaries and explicit KEEP/REUSE/DEFER decisions.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

One responsibility per file: Repair header, jobs, labor/vendor, parts, immutable evidence,
predecessor extensions and focused wizards are separated. Helpers are short and named by
business meaning. No opaque generic framework is allowed.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Repair Order provides real statusbar transitions, context-aware header actions, smart
buttons, body actions, the four FleetWise work areas, meter/warranty context, PM/Tickler
handoff, audit evidence, totals and chatter. Part and Job forms have real lifecycle/row actions.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every browsable owner/extension is mapped in `FLEETONE_REPAIR_UI_UX_MATRIX.md`, including
standalone Labor and Part operator screens and read-only audit evidence.

## HARD GATE 8 — SEARCH VIEW WAJIB

Dedicated Odoo 19 Search views exist for Repair Order, Repair Job Analysis, Labor/Vendor,
Repair Part, RO Part Transaction and RO Update Logging. Search root/group structures avoid
legacy Odoo-incompatible attributes.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Use Odoo 19 `<list>` with operational identifiers, Unit/context, lifecycle badges, monetary
values/totals, optional columns, decorations and meaningful row actions. Audit lists remain
read-only.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

Repair Viewer/User/Auditor/Manager/Admin roles, ACLs, company rules, backend group checks,
state guards and module-private capability tokens are authoritative. Button invisibility is
only UX. Posted/closed/immutable evidence cannot be rewritten through ordinary ORM calls.
Repair User receives only the predecessor capabilities needed to call protected Meter and
Inventory owner services.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Prefer conventional explicit Odoo ORM, readable field groups, stable external IDs, explicit
validation messages and short named service helpers. No clever metaprogramming, raw SQL for
normal behavior, or hidden bypass context flags.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments/docstrings explain **why**: FleetWise semantics, model ownership, evidence
immutability, Odoo Stock handoff, capability-token boundaries and intentional deferrals. They
must not merely narrate obvious syntax.

## HARD GATE 14 — CODEX RETRY LIMIT

A future runtime repair may use Codex only after ChatGPT identifies a proven root cause and
defines exact affected files, allowed/forbidden changes and acceptance evidence. Maximum
**three bounded repair cycles** exist for a runtime gate. Nested Codex, speculative broad
patching, simplification for tests and endless retry are forbidden. After the limit, perform
architecture/root-cause review before any new bounded scope.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`FLEETONE_REPAIR_ENTERPRISE_COMPLETENESS_MATRIX.md` separately records source and runtime
status for preservation, FleetWise parity, owners, security, Odoo 19 compatibility, UI/UX,
Stock/Inventory, Meter, PM/Tickler, evidence, reports and tests. **SOURCE PASS is never
RUNTIME PASS, FINAL/FROZEN, or production readiness.**


