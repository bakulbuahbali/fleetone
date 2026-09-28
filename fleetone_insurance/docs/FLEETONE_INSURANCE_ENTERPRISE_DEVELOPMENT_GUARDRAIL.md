# FleetOne Insurance — Enterprise Development Guardrail

This document is a hard gate, not optional guidance.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0
PROJECT=FleetOne standalone; ADDON=`fleetone_insurance`; ORDER=#33; TARGET=Odoo 19 CE; BLUEPRINT=FleetWise Documentation Version 6; AUTHORITATIVE_SOURCE=latest supplied composite; BACKUPS=every digit-prefixed basename excluded; PREDECESSORS=#1–#32 only; LATER_DEPENDENCIES=#34+ forbidden; CORE247=forbidden/not applicable; RUNTIME=must be proven separately.

## HARD GATE 1 — CODEX BUKAN ARCHITECT
Architecture, model ownership, dependency direction, lifecycle, security and acceptance criteria are fixed before any Codex use. Codex is a bounded implementation worker only: not architect, not simplifier and not an autonomous retry engine. This direct build uses `CODEX_EXECUTED: NO`.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION
Preserve the active Tracker `_prepare_insurance_bridge_payload()` exactly, including six payload keys, and preserve historical ACL XML ID `access_fleetone_insurance_fleetone_insurance`. Reconcile the meaningful old design intent for Policy, Claim, Coverage, Premium, Endorsement, expiry/renewal, Vehicle/Partner/Purchase links and reports. Commented tutorial controller/demo/model scaffold is not a business feature and is rejected with reason, not silently treated as implementation.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS
Completion requires business lifecycle, effective Unit coverage, claim evidence, renewal/endorsement, backend security, multi-company integrity, professional UI, reports, predecessor ownership, maintainability, deterministic source gates and separate real Odoo runtime acceptance. Test count alone never establishes completeness.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY
`FLEETONE_INSURANCE_FULL_STRUCTURAL_INVENTORY.md` records owned models, transient workflows, predecessor extensions, UI/report/security assets and explicit ownership decisions.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE
One responsibility per focused model file. Policy, coverage term, Unit coverage, premium, endorsement, claim, cost, immutable event and predecessor extensions are separate. Wizards are small explicit transient models. No opaque metaprogramming or generic rule engine.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN
Policy and Claim forms follow operator workflow: identity/context, coverage or incident detail, commercial evidence, provenance, lifecycle evidence and closure. Header buttons, real statusbar, smart buttons, body actions and One2many row actions must call real backend methods.

## HARD GATE 7 — UI/UX MATRIX PER MODEL
Every independently browsed persistent model has an explicit List/Form/Search decision. Policy/Claim add Kanban/Calendar/Pivot/Graph where useful; monetary evidence adds Pivot/Graph; immutable events remain read-only.

## HARD GATE 8 — SEARCH VIEW WAJIB
Every independently browsed persistent model has a dedicated Odoo 19 Search view with operational fields, filters and plain `<group>` group-by containers.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY
Odoo 19 `<list>` views expose business identity, state, dates, resources, amounts, badges/decorations and useful row actions. Evidence models prohibit destructive list editing.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI
Invisible/readonly XML never substitutes for ACL/rule/backend authorization. Workflow/evidence fields reject direct RPC/import mutation. Audit events are immutable. Cross-company Policy/Unit/Claim/Contract relationships fail closed.

## HARD GATE 11 — DATABASE IDENTIFIER & ORM NAMING SAFETY
Legacy `_sql_constraints` is forbidden; use `models.Constraint`. PostgreSQL identifiers must remain <=63 bytes. Many2many relation names must be explicit/short when required. Unsafe multiple ORM-base inheritance, duplicate XML IDs, duplicate model ownership and invalid inline child-field references fail closed. Odoo 19 Search `<group>` uses no legacy presentation attributes.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY
Use direct ORM code, explicit business names, short helpers, shallow control flow, readable validations and stable XML IDs. No dynamic `eval`, no hidden state-transition engine, no source generation inside runtime logic.

## HARD GATE 13 — COMMENTS YANG BERGUNA
Comments/docstrings explain ownership, security boundaries, compatibility and non-obvious Odoo decisions. They do not restate obvious syntax.

## HARD GATE 14 — CODEX RETRY LIMIT
Any future source-proven runtime failure allows at most **two bounded correction cycles**. Each cycle consumes the exact current evidence, repairs the root-cause family without simplification, reruns deterministic gates and stops after cycle 2 if still failing. Nested Codex and infinite retry loops are forbidden.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX
`FLEETONE_INSURANCE_ENTERPRISE_COMPLETENESS_MATRIX.md` separates source completeness from install/upgrade/runtime acceptance. Source/static PASS is never a MOVE_READY or production-runtime claim.

