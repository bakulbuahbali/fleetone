
# FleetOne Tire — Enterprise Development Guardrail

## Mission and fixed identity

- PROJECT: FleetOne standalone
- ADDON: `fleetone_tire` (#19 of 40)
- TARGET: Odoo 19 Community
- AUTHORITATIVE IMPLEMENTATION BASELINE: active FleetOne source whose basenames do not begin with `0`
- FUNCTIONAL BLUEPRINT: FleetWise Documentation Version 6, especially Tire Inventory Module pp. 104–106 and Tire code tables around pp. 31–32
- PREDECESSOR CONTRACTS: Base, Vendor, Vehicle, Meter, Inventory, Fuel and Purchase
- CORE247 DEPENDENCY: FORBIDDEN
- LATER FLEETONE ADDON DEPENDENCY: FORBIDDEN
- RUNTIME STATUS: must be proven separately

The numbering below follows the user's exact gate list. **Hard Gate 11 is intentionally not invented.**

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

Before implementation, establish project, addon, baseline, preservation rule, allowed changes, forbidden changes and current verified status. For this build, allowed changes are Odoo 19 compatibility, defect repair, FleetWise parity, no-loss enterprise completion, security hardening, tests/documentation and readable refactoring. Forbidden changes include silent deletion, Core247 coupling, reverse dependency to addon #20+, duplicate Unit/Product/Stock/Purchase authority, and false runtime claims.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Codex is only a bounded implementation worker after architecture and acceptance criteria are fixed. It may repair a proven runtime defect but may not redesign model ownership, remove Tire lifecycle capabilities, replace Odoo/FleetOne predecessor authorities, weaken security, or decide a feature is unnecessary.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Inventory every active file, executable model/API/XML-ID/ACL and intended active business contract. Basenames beginning with `0` are explicit backups and excluded. The active tutorial files had no executable Tire business model, but their live filenames and legacy ACL XML ID are preserved/hardened. The active manifest/intended structure promised Tire inventory, mount/rotate, inspection, flat/repair, retread and KPI behavior; the corrected addon implements those semantics rather than dropping them.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

A green test is not completion. Completion requires FleetWise semantics, lifecycle integrity, predecessor integration, no duplicate authority, security, professional usability, audit evidence, reports, maintainable code, documentation and later real install/upgrade acceptance.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

`docs/FLEETONE_TIRE_FULL_STRUCTURAL_INVENTORY.md` records the baseline, ignored backups, model ownership, integrations, security, UI/report/test assets and preservation decisions.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

One business concept per focused Python file; shared helpers stay small; workflow methods use explicit names; model/security/view/report/wizard/test concerns remain separated. Avoid framework-within-framework abstractions that make manual repair difficult.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Forms must support real Tire operations. The Tire form has lifecycle action buttons, a real statusbar, smart buttons, statistics, procurement/cost evidence, meter evidence, history tabs, body buttons and contextual warnings. Flat/Retread/Inspection forms use explicit Draft→Posted workflow. Buttons exist only where a real backend operation exists.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every user-facing persistent model and predecessor extension is recorded in `docs/FLEETONE_TIRE_UI_UX_MATRIX.md`, including whether it needs Form/List/Search/Kanban/Pivot/Graph or embedded-only treatment.

## HARD GATE 8 — SEARCH VIEW WAJIB

Every independently browsed Tire persistent model has a dedicated useful search view: Tire, Definition, Manufacturer, Location, Movement, Flat, Retread and Inspection.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

All browse models use Odoo 19 `<list>` with meaningful business columns, optional detail columns, badges/decorations where useful, totals on cost/distance measures and action buttons only where operationally useful.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

ACLs, record rules and backend method authorization are authoritative. Tire placement/mileage/scrap and posted evidence are protected even if an RPC caller bypasses the UI. Private object capability tokens protect internal writes. Automatic Meter synchronization uses narrowly scoped sudo only after authoritative Meter posting.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Prefer explicit ORM code, readable validation messages, short business helpers and predictable workflow sections. Names map to FleetWise/Odoo concepts. Avoid clever metaprogramming and unnecessary indirection.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain ownership, security boundaries, mileage continuity, stock-authority decisions, retread cumulative-distance semantics or Odoo 19 compatibility—not obvious syntax.

## HARD GATE 14 — CODEX RETRY LIMIT

Any future Codex repair is limited to **three bounded repair/validation cycles** for one proven runtime defect class. Before each cycle, record the exact traceback and root-cause hypothesis. No nested Codex, no architecture reopening, no feature deletion to obtain PASS, and no manufactured success marker. After cycle 3, stop and report blockers.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`docs/FLEETONE_TIRE_ENTERPRISE_COMPLETENESS_MATRIX.md` separately tracks source/static completion, FleetWise parity, preservation, security, UI, integration, tests and runtime acceptance. Source PASS never means runtime PASS.

