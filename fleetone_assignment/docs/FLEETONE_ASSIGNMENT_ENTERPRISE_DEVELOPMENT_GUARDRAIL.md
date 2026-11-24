
# FleetOne Assignment — Enterprise Development Guardrail

## Mission and immutable boundary

Build `fleetone_assignment` as addon **#26** for standalone FleetOne on Odoo 19 Community. The authoritative baseline is the latest supplied FleetOne source, excluding every file whose **basename begins with a digit `0`**. FleetWise Documentation Version 6 is the functional direction. Addon #26 may use completed predecessors #1–#25 but may never hard-depend on #27 or later.

`Codex` is not used as architect. If Codex is used for a later runtime repair, it is a bounded implementation worker only.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

PROJECT=FleetOne standalone; ADDON=`fleetone_assignment`; ORDER=#26; TARGET=Odoo 19 CE; BLUEPRINT=FleetWise V6; AUTHORITATIVE_SOURCE=latest active composite; PREDECESSORS=#1–#25; LATER_DEPENDENCIES=forbidden; RUNTIME_STATUS=must be proven separately.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Architecture, model ownership, dependencies, security and acceptance criteria are fixed before any Codex work. Codex may repair only a source-proven defect inside those boundaries. It may not delete/simplify ownership, invent a parallel Unit/Driver engine, or retry indefinitely.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Preserve the active Tracker bridge method `_prepare_assignment_bridge_payload`, the historical ACL XML ID, and every meaningful intent from the active design document. Commented tutorial controllers/templates/demo are not business capability and are rejected with reason. The exact predecessor handoff model `fleetone.driver.assignment` is reclaimed by #26 rather than renamed. All 15 published fields and all 9 published methods are a no-loss contract; predecessor `state` (`active`/`closed`) may not be replaced by a parallel status design.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Completeness requires real Unit–Driver lifecycle, full Driver #7 15-field/9-method handoff preservation, overlap prevention, Driver compliance, current-driver switch/clear synchronization, anti-bypass protection for live controlled Assignments, immutable history, SLA, reassignment/handover, security, professional UI, reports, owner-safe integrations, maintainable code, source validation, at least 30 meaningful prepared runtime tests, and separate real runtime acceptance.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

`FLEETONE_ASSIGNMENT_FULL_STRUCTURAL_INVENTORY.md` inventories the active baseline, corrected model identities, UI/security/report assets, and ownership decisions.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Business responsibilities are separated into focused files: header, line, immutable history, Unit–Driver periods, setup masters, predecessor extensions, wizards, security, views, reports, tests and validator. No giant generated service framework or hidden metaprogramming.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

The Assignment form follows operator flow: identity/context, Unit–Driver work area, schedule/SLA, instructions/handover, operational-rate reference, immutable history and Unit–Driver periods. Header workflow buttons, real statusbar, smart buttons, useful body buttons and One2many row buttons are backed by actual methods.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every browsable owned model has an explicit List/Form/Search decision. Assignment adds Kanban/Calendar, Assignment Line adds Pivot/Graph, while evidence models remain read-only. Extensions add navigation only rather than duplicating predecessor forms.

## HARD GATE 8 — SEARCH VIEW WAJIB

Every independently browsed owned persistent model has a dedicated Odoo 19 search view with operational fields, filters and plain `<group>` group-by containers.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Lists use Odoo 19 `<list>`, meaningful identifiers/state/date/resource columns, badges/decorations and optional detail columns. Evidence lists do not expose destructive editing.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

ACLs, company rules and backend method guards are authoritative. Invisible buttons are not authorization. Lifecycle fields, immutable history and Unit–Driver period identity/evidence cannot be mutated through ordinary RPC/import. A live controlled Assignment cannot be bypassed by clearing Unit current Driver or directly closing/archiving/reopening its period. Bridge-only Close/Reopen must keep Unit current Driver synchronized. Cross-domain current-driver synchronization uses a narrowly bounded elevated write only after explicit Unit/Driver/company validation.

## HARD GATE 11 — DATABASE IDENTIFIER & ORM NAMING SAFETY

- legacy `_sql_constraints` is forbidden; use `models.Constraint`;
- PostgreSQL identifiers must stay within 63 bytes;
- any Many2many relation must be explicit/short when auto naming risks the limit;
- ORM model classes may not mix `models.Model`, `TransientModel`, or `AbstractModel` with extra Python bases that can break Odoo registry `__bases__` rewriting;
- duplicate model ownership and duplicate XML IDs fail closed;
- Odoo 19 search `<group>` uses no legacy `expand`, `string`, or `name` presentation attributes.
- fields rendered inside inline One2many/Many2many subviews must resolve against the child comodel, not merely the parent view model.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Use direct ORM code, explicit method names, shallow helpers, readable validations and stable XML IDs. Business state changes happen through named actions rather than generic dynamic execution.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain ownership, security boundaries, predecessor compatibility and non-obvious Odoo decisions. They do not restate obvious syntax.

## HARD GATE 14 — CODEX RETRY LIMIT

For any later proven runtime failure class, Codex is limited to **two bounded correction cycles**. Each cycle must consume the exact failure evidence, fix the related root cause family, rerun the same deterministic gates, and stop after the second failed cycle with blockers. Nested Codex and infinite retry loops are forbidden.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`FLEETONE_ASSIGNMENT_ENTERPRISE_COMPLETENESS_MATRIX.md` separates source completeness from Windows Odoo runtime acceptance. Source/static PASS never means installation or production runtime PASS.

