
# FleetOne Purchase — Enterprise Development Guardrail

## Mission and permanent boundary

Build `fleetone_purchase` as FleetOne addon #18 for standalone Odoo 19 Community using the **active supplied FleetOne source** plus FleetWise Documentation Version 6. Any source file whose basename starts with digit `0` is a backup and is not an implementation baseline or production artifact.

- PROJECT: FleetOne
- ADDON: `fleetone_purchase`
- DEVELOPMENT ORDER: #18, after `fleetone_supplies` #17 and before `fleetone_tire` #19
- AUTHORITATIVE IMPLEMENTATION BASELINE: active supplied FleetOne source, basename-`0*` excluded
- FUNCTIONAL BLUEPRINT: FleetWise Documentation Version 6, Purchase/Receive/Automated PO scope
- PLATFORM: Odoo 19 Community
- ARCHITECTURE: standalone FleetOne; Core247 dependency forbidden
- PRESERVATION: fail-closed; meaningful active contract preserved or explicitly ledgered
- RUNTIME: must be proven separately

The numbering below follows the user's exact list. **Hard Gate 11 is intentionally not invented.**

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

Before implementation, record Project, Addon, authoritative baseline, functional blueprint, preservation rule, allowed changes, forbidden changes and current verified status. For this build, allowed changes are Odoo 19 adaptation, defect correction, security hardening, no-loss integration with predecessors, professional UI, tests/documentation and human-friendly refactoring. Forbidden changes include silent deletion, later-addon dependency, Core247 coupling, fake runtime claims, direct stock-quant mutation and a parallel purchase engine.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Codex is a bounded implementation worker only. Architecture, ownership, security boundary, FleetWise mapping, UI matrix and acceptance criteria are fixed before Codex may touch code. Codex may not decide that a FleetOne feature is unnecessary, replace Odoo/FleetOne authorities with a new abstraction, move model ownership, simplify away evidence, launch nested Codex, or retry indefinitely. Codex was **not executed** to create this artifact.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Inventory every active non-backup file, model/extension, field, method, XML ID, ACL, rule, action, menu, wizard, data/report and downstream helper. The original active Purchase source has 12 files and no executable Purchase business model; its tutorial placeholders are not promoted into public attack surface. The historical ACL ID is preserved and hardened. The original folder-structure purchasing intent is implemented against verified predecessor contracts rather than silently discarded.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Completeness requires FleetWise semantics, authoritative-model ownership, data integrity, partial receipt/backorder behavior, cost evidence, security, professional usability, reporting/navigation, source preservation, documentation and separate runtime acceptance. Static/test PASS never equals production completion.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

Maintain `FLEETONE_PURCHASE_FULL_STRUCTURAL_INVENTORY.md` and the preservation ledger. Record original active/ignored files, corrected model identities, constraints, XML/ACL evidence and ownership decisions.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Use focused files by responsibility: PO header, PO lines, receipts/moves, supplier info, settings, Part navigation, low-stock wizard, close-remaining wizard, security, views, reports, tests and docs. Prefer explicit business methods and shallow helpers. A maintainer must be able to edit the addon manually without reverse-engineering a framework.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Forms must support actual work. Purchase Order has FleetWise/Odoo lifecycle actions, statusbar, smart buttons, Part-line grid, receipt progress, issue evidence, notes/terms, body actions and chatter. Receive PO extends the canonical Odoo Picking form with receipt-specific actions and evidence. Buttons are added only when they execute a real operation/navigation.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every user-facing model/extension is mapped in `FLEETONE_PURCHASE_UI_UX_MATRIX.md`. API-only helpers and transient line models are explicitly identified rather than receiving decorative menus.

## HARD GATE 8 — SEARCH VIEW WAJIB

Every independently browsed Purchase surface owned by this addon has a useful search view: Purchase Orders, PO Receipts, Purchase Line Analysis and Vendor Prices. Existing canonical Odoo/FleetOne masters reuse their established search/actions where appropriate.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Use Odoo 19 `<list>`, useful business columns, optional evidence columns, state decorations/grouping and safe multi-edit only where appropriate. No legacy `<tree>` production views.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

ACLs, company rules and backend method authorization are authoritative. Issued PO immutability, manager-only close remaining, receipt evidence, supplier metadata and ledger/cost tokens are enforced in Python. `groups`, `readonly` and `invisible` exist for usability only.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Use descriptive names such as `fleetone_receipt_location_id`, `_check_fleetone_purchase_contract`, `_fleetone_prepare_receipt_snapshots` and `_fleetone_finalize_receipt`. Avoid meta-programming and hidden state machines. Keep Odoo authorities visible in code.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain ownership, FleetWise-to-Odoo adaptation, security boundaries and why before-cost evidence must be captured before physical stock completion. Do not retain generated commentary that merely repeats syntax.

## HARD GATE 14 — CODEX RETRY LIMIT

If a proven Windows runtime defect later requires Codex, maximum **three bounded repair/validation cycles**. Each cycle must inventory all current failures, group cascades by root cause and repair the candidate only. After cycle 3, stop and report blockers. Never weaken tests, delete business behavior, manufacture PASS markers or start a nested Codex process.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`FLEETONE_PURCHASE_ENTERPRISE_COMPLETENESS_MATRIX.md` separately records preservation, FleetWise parity, ownership, UI, security, constraints, tests, documentation, static validation and runtime status. Source readiness is never labelled runtime PASS.

