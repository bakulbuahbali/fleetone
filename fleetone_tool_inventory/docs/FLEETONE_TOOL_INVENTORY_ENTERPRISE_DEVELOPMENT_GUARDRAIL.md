# FleetOne Tool Inventory — Enterprise Development Guardrail

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0
PROJECT=FleetOne standalone; ADDON=`fleetone_tool_inventory`; ORDER=#30; TARGET=Odoo 19 CE; BLUEPRINT=FleetWise V6; BASELINE=latest supplied FleetOne composite excluding every digit-prefixed basename; PREDECESSORS=#1–#29; #31+=forbidden dependencies.

## HARD GATE 1 — CODEX BUKAN ARCHITECT
Architecture, ownership, dependencies, security and acceptance criteria are fixed here. Codex is not used in this build. For a future proven runtime defect it may perform at most two bounded correction cycles for that failure class and may not simplify ownership/tests/security.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION
Preserve Tracker #11's 49-name Tool Inventory handoff correctly: 46 owner-safe fields and 38 methods in #30; three future-comodel relations remain named #31 contracts. Preserve Tracker `hr.employee` 14 fields/30 methods. Preserve historical ACL ID `access_fleetone_tool_inventory_fleetone_tool_inventory`. Reject only nonfunctional tutorial scaffold and digit-prefixed backups.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS
Completeness requires real serialized identity, lifecycle, storage custody, inspections, calibration, counts, immutable audit evidence, enterprise security/UI/reporting and owner-safe integration. Test count alone is insufficient; Windows runtime is a separate gate.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY
See `FLEETONE_TOOL_INVENTORY_FULL_STRUCTURAL_INVENTORY.md`.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE
Focused model files separate asset, category, movement, inspection, calibration, physical count, audit events and predecessor extensions. Wizards are focused operator transactions. No generated service framework or hidden metaprogramming.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN
Main Tool form follows identity → storage/custody → lifecycle → financial reference → specification → evidence. Header statusbar/actions, smart buttons, body workflow buttons and inline evidence navigation are backed by actual methods.

## HARD GATE 7 — UI/UX MATRIX PER MODEL
See `FLEETONE_TOOL_INVENTORY_UI_UX_MATRIX.md`.

## HARD GATE 8 — SEARCH VIEW WAJIB
Every independently browsed owned persistent model has a dedicated Odoo 19 Search view.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY
Operational lists expose stable identity, date/resource/status/condition, badges, totals where relevant and row actions. Immutable evidence lists disable create/edit/delete.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI
ACLs, company rules and model methods are authoritative. Lifecycle and evidence fields cannot be forged by hidden-button bypass, RPC or import. Immutable evidence refuses write/unlink.

## HARD GATE 11 — DATABASE IDENTIFIER & ORM NAMING SAFETY
No legacy `_sql_constraints`; use `models.Constraint`. PostgreSQL identifiers stay <=63 bytes. No unsafe ORM Python multiple inheritance. Odoo 19 `<list>`/modifier/search grammar is enforced. Inline relational child fields/buttons are validated against the child comodel.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY
Explicit state methods, shallow helpers, readable domains and stable XML IDs. No arbitrary eval/domain engine.

## HARD GATE 13 — COMMENTS YANG BERGUNA
Comments explain ownership, #31 boundary, immutable evidence and narrow elevation; obvious syntax is not narrated.

## HARD GATE 14 — CODEX RETRY LIMIT
Maximum two bounded Codex correction cycles per source-proven runtime failure class. No nested Codex, no infinite retry, no weakening validators/tests.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX
See `FLEETONE_TOOL_INVENTORY_ENTERPRISE_COMPLETENESS_MATRIX.md`. Source/static PASS never means Windows install/upgrade/runtime PASS.
