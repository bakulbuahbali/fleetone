# FleetOne Documents — Enterprise Development Guardrail

## Mission

Build `fleetone_documents` #10 from the active FleetOne source and FleetWise Documentation Version 6 as a standalone Odoo 19 Community enterprise document-control layer. Basenames beginning with `0` are backup/history files and are neither implementation baseline nor production output.

Permanent boundary:

- `FLEETONE_STANDALONE: YES`
- `CORE247_DEPENDENCY: FORBIDDEN`
- `ORIGINAL_ACTIVE_SOURCE: AUTHORITATIVE`
- `FLEETWISE_V6: FUNCTIONAL_BLUEPRINT`
- `PREDECESSOR_DIRECTION: #10 MAY DEPEND ONLY ON #1-#9`
- `RUNTIME_STATUS: MUST_BE_PROVEN SEPARATELY`

The numbering follows the user's exact list. **Hard Gate 11 is intentionally not invented.**

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

PROJECT=FleetOne. ADDON=`fleetone_documents`. BASELINE=latest active source excluding basename-`0*`. ALLOWED=Odoo 19 compatibility, defect repair, security hardening, enterprise UI completion, explicit predecessor integration, no-loss human-friendly refactor, tests and evidence. FORBIDDEN=silent deletion, Core247 coupling, later-addon dependency, duplicate master/document engine, and false runtime claims.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Codex is only a bounded implementation worker after architecture and acceptance criteria are fixed. It may not decide ownership, remove business contracts, simplify away fields/methods/views, create a parallel document engine, or retry indefinitely.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Inventory every active model/extension/mixin, field, method, XML/ACL contract and file. Original source capabilities are kept or explicitly reconciled to a named owner. The Driver #7 document handoff is an input contract, not permission to discard those identities.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Static syntax, test PASS, or successful install alone is not enterprise completion. Completion includes source preservation, ownership, data integrity, real workflow, security, usable UI, predecessor integration, documentation and separate runtime acceptance.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

`docs/FLEETONE_DOCUMENTS_FULL_STRUCTURAL_INVENTORY.md` records the active baseline, corrected identities, files, fields/methods, compatibility models and additions.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Keep central document concerns in focused files. Extensions are isolated by predecessor domain. Wizards, security, data, views, tests and validation scripts remain separate. Prefer clear business names and shallow helpers.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Forms must support real document work. `fleetone.document` uses a real lifecycle statusbar; business actions are backed by backend methods; smart buttons navigate genuine relations; Upload/Link/Reassign are real operations; the version One2many includes genuine row actions.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every user-facing model or extension has an explicit UI decision in `docs/FLEETONE_DOCUMENTS_UI_UX_MATRIX.md`.

## HARD GATE 8 — SEARCH VIEW WAJIB

Each independently browsed persistent Documents model has a useful search view. Compatibility registers also have search views because they remain navigable preservation contracts.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Use Odoo 19 `<list>` with useful operational columns, badges/decorations and row actions. Avoid placeholder CRUD grids.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

ACLs, record rules and method-level checks are authoritative. Direct lifecycle bypass, confidential open/download, reassignment and physical deletion are secured in backend code even if RPC methods are called without the form.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Prefer explicit ORM code, readable sections, small helpers, predictable naming, direct error messages and maintainability by a human developer.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain ownership, security boundaries, handoffs, compatibility or non-obvious Odoo behavior. They must not merely restate syntax.

## HARD GATE 14 — CODEX RETRY LIMIT

If Codex is later used for a proven runtime defect, it is limited to three bounded repair/validation cycles. No nested Codex. No architecture redesign. No manufactured PASS marker. After three cycles, stop with the remaining blocker and evidence.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`docs/FLEETONE_DOCUMENTS_ENTERPRISE_COMPLETENESS_MATRIX.md` tracks preservation, FleetWise parity, model/data, UI, security, tests, documentation, static validation and runtime separately. `SOURCE_STATIC_VALIDATION: PASS` can never be substituted for `RUNTIME: PASS`.

