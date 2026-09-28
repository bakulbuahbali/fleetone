# FleetOne Recall — Enterprise Development Guardrail

This document is a **hard gate**. Syntax PASS, XML PASS, unit-test PASS, or a green Codex message cannot override a failed preservation, ownership, security, UI/UX, database-safety, or runtime gate.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

- PROJECT: FleetOne standalone.
- ADDON: `fleetone_recall` #25.
- TARGET: Odoo 19 Community.
- AUTHORITATIVE BASELINE: latest active FleetOne source supplied by the user.
- FUNCTIONAL BLUEPRINT: FleetWise Documentation Version 6, Recall Campaign Forms p.71.
- BACKUP RULE: ignore every file whose **basename begins with digit `0`**.
- PREDECESSOR LIMIT: only FleetOne #1–#24 may be consumed.
- OWNER: Recall Campaign orchestration, selected Unit membership/snapshots, Recall provenance, Recall immutable event evidence.
- PRESERVATION: valid active feature intent is preserved by default.
- ALLOWED: Odoo 19 correction, no-loss enterprise completion, security/data hardening, readable refactoring, tests/docs.
- FORBIDDEN: Core247 coupling; #26+ dependencies/references; second Unit/Repair/Tickler/Workshop/History authority; silent feature deletion; false runtime claims.
- VERIFIED PHASE: source/static only until actual Windows Odoo evidence exists.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Codex is a bounded implementation worker only. It may implement this already-established contract, correct proven defects, and run prescribed checks. It may not redesign FleetOne, move ownership, simplify away business capability, invent parallel engines, modify predecessors, launch nested Codex, or loop until a desired status appears.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Inventory every active file/model/field/method/XML ID/action/menu/view/security/data/report/wizard/test intent before changing it. The original executable Recall source is mostly tutorial scaffold, but `docs/folder_file_structure.md` contains meaningful recall product intent. Tutorial placeholders are not promoted to business architecture; meaningful campaign/unit/RO-or-Tickler/security/report intent is implemented and documented.

Historical ACL XML ID `access_fleetone_recall_fleetone_recall` is retained, but safely repointed to the real campaign model and Recall User role instead of broad `base.group_user` full CRUD.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Completeness requires FleetWise semantics, correct owner reuse, lifecycle integrity, immutable provenance, secure multi-company behavior, professional UI, reports, maintainable code, dependency direction, tests, documentation, static validation, and later real runtime acceptance. Tests are evidence, not the definition of completion.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

`FLEETONE_RECALL_FULL_STRUCTURAL_INVENTORY.md` records original active source, final models/extensions/transients, dependencies and preservation decisions. Missing or unexplained ownership is a failed gate.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Keep responsibilities separated:
- campaign header/lifecycle;
- Unit membership/snapshots;
- immutable event evidence;
- one predecessor bridge per file;
- one wizard responsibility per file;
- security/data/views/reports/tests/docs/scripts separated.

Use short explicit helpers and ordinary ORM code. No generic metaprogramming framework.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Campaign form must support real work: real lifecycle statusbar, Select Units, Mark Ready, Generate Actions, Sync, Close/Cancel, progress, smart navigation, detailed instructions, controlled One2many and audit trail. Buttons exist only for real backend operations. Unit form must expose source/action traceability and manager exception handling.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every user-facing model/extension has an explicit UI decision in `FLEETONE_RECALL_UI_UX_MATRIX.md`. Non-browsed internals and transients are documented rather than given decorative menus.

## HARD GATE 8 — SEARCH VIEW WAJIB

Every independently browsed persistent Recall model has a search view:
- `fleetone.recall.campaign`
- `fleetone.recall.unit.line`
- `fleetone.recall.event`

Searches include business fields, useful filters and groupings. Odoo 19 search `<group>` containers must remain plain and may not use legacy `string`, `expand`, or `name` attributes.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Use Odoo 19 `<list>`, sensible columns, optional secondary fields, state/overdue decorations, business ordering and row actions only where safe. Recall Units additionally support list-bound bulk action generation whose backend rechecks authorization and one-campaign scope.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

Hidden buttons never substitute for backend security. ACLs, company rules and method authorization are authoritative. Recall-origin Repair/Tickler creation requires an unforgeable process-local token plus predecessor authorization. Direct origin mutation is rejected. Immutable events cannot be altered. No public controller is created.

## HARD GATE 11 — DATABASE IDENTIFIER & ORM NAMING SAFETY

Before packaging:
- reject legacy `_sql_constraints`;
- use `models.Constraint`;
- keep model/table/constraint/index/relation identifiers within PostgreSQL's 63-byte identifier limit;
- every custom Many2many uses an explicit short relation table and short columns when a physical relation is required;
- reject unsafe direct multiple inheritance combining an Odoo ORM base with arbitrary plain-Python bases;
- keep stable technical names and avoid duplicate/colliding XML IDs;
- validate Odoo 19-safe search groups and `<list>` syntax.

This gate is mandatory even if Python/XML parse succeeds.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Prefer explicit business names, straightforward recordsets, shallow branches, readable validation messages, ordinary Odoo Commands, and focused methods. A maintainer must be able to change selection rules, action generation, lifecycle, fields, views and reports manually without reverse-engineering a framework.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain ownership, security boundaries, immutable evidence, why `sudo()` is narrowly used, or why a predecessor owns an operation. Delete generated comments that merely restate syntax.

## HARD GATE 14 — CODEX RETRY LIMIT

A Codex repair session is limited to **two bounded correction cycles per proven failure class** for this addon. Before each correction it must identify the first real failure and related failure family, fix that family together, rerun prescribed validation, and stop after cycle two with blockers if unresolved. No nested Codex and no infinite retry.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`FLEETONE_RECALL_ENTERPRISE_COMPLETENESS_MATRIX.md` separately records preservation, FleetWise parity, ownership, data integrity, UI/UX, security, database naming safety, tests, documentation, source validation and runtime status. Source PASS can never be relabeled as runtime PASS.

