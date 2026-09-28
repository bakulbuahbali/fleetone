# FleetOne License & Certification — Enterprise Development Guardrail

## Mission and permanent boundary

Build `fleetone_license_cert` as addon **#8** of standalone FleetOne on Odoo 19 Community.

- PROJECT: FleetOne
- ADDON: `fleetone_license_cert`
- AUTHORITATIVE IMPLEMENTATION BASELINE: current active source from the supplied full FleetOne export
- BACKUP EXCLUSION: every file whose **basename begins with digit `0`**
- FUNCTIONAL BLUEPRINT: FleetWise Documentation Version 6, Employee License / Certification
- PREDECESSORS: `fleetone_base`, `fleetone_security`, `fleetone_vendor`, `fleetone_cost`, `fleetone_vehicle`, `fleetone_component`, `fleetone_driver`
- DIRECT DEPENDENCY DIRECTION: predecessor-only; no later FleetOne addon dependency
- CORE247 DEPENDENCY / INTEGRATION: FORBIDDEN / NOT APPLICABLE
- CANONICAL DRIVER MASTER: `fleetone.driver` from addon #7
- RUNTIME STATUS: must be proven separately on the user's Odoo environment
- IMPLEMENTATION MODE: Direct Full Addon Build; Codex is not required for initial implementation

The numbering below follows the user's list exactly. **Hard Gate 11 is intentionally not invented.**

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

Before implementation establish PROJECT, ADDON, authoritative baseline, preservation rule, allowed change, forbidden change, predecessor status, ownership boundaries and current verified runtime status.

Allowed: Odoo 19 compatibility, defect repair, no-loss ownership reconciliation, security hardening, enterprise workflow/UI completion, tests, documentation, human-friendly refactoring.

Forbidden: silent feature deletion, second Driver master, vehicle-license engine in addon #8, dependency on #9/#10/#28 or later addons, Core247 coupling, UI-only security, false runtime claims.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Codex is only a bounded implementation worker after architecture, ownership, preservation rules and acceptance criteria are established. Codex may not redesign FleetOne, decide an original entity is unnecessary, simplify scope for a green test, introduce a parallel master, move ownership on its own, or launch nested Codex.

This direct full corrected build was produced without executing Codex.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Preservation is fail-closed. Inventory every active model/extension/abstract/transient, field, method, constraint, XML ID, ACL ID, rule, group, action, menu, view, sequence, cron, public helper and downstream API.

`fleetone.driver.license`, `fleetone.driver.medical`, and `fleetone.driver.training` are explicit handoffs from finished addon #7 and are reconciled here. Vehicle-owned identities from the original addon are not silently deleted; they are recorded as `MOVE_TO_NAMED_OWNER` for `fleetone_license` #9.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Syntax PASS, static PASS or automated test PASS is only evidence. Enterprise completeness additionally requires FleetWise parity, structural preservation, real business semantics, lifecycle integrity, documentary evidence, backend authorization, multi-company scope, professional usability, dependency direction, downstream contracts, maintainability and separate actual Odoo install/upgrade acceptance.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

Maintain `FLEETONE_LICENSE_CERT_FULL_STRUCTURAL_INVENTORY.md` and `scripts/original_active_contract.json`. The deterministic validator compares the current candidate against the original active source and the Driver handoff contracts.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Keep responsibilities explicit: shared access helper, common license/cert mixin, type masters, Driver License, Driver Certification, Medical, Training, Driver/HR/Partner bridges, settings, wizard, security, views, tests, validator and documentation. Avoid dynamic model factories, giant service frameworks and opaque metaprogramming.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Forms must support real operator work. Header buttons represent real lifecycle/result operations; statusbars represent actual workflow state; smart buttons navigate related evidence; body buttons perform evidence/review operations; One2many row buttons open real child records. Decorative buttons and fake statusbars are forbidden.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every user-facing persistent model and inherited master is classified in `FLEETONE_LICENSE_CERT_UI_UX_MATRIX.md` with its list/form/search/actions/statusbar/smart-button decision.

## HARD GATE 8 — SEARCH VIEW WAJIB

Every independently browsed persistent model has an explicit useful Search view: License Type, Certification Type, Driver License, Driver Certification, Medical / Screening and Training. Filters cover real compliance/expiry/result states and useful grouping.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Use Odoo 19 `<list>`, operational columns, optional details, badge widgets, meaningful decorations, totals where relevant and row Open actions. Lists are designed for fleet/compliance operations, not scaffold demonstration.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

ACLs, record rules and Python methods are authoritative. Critical state/result changes cannot be bypassed by direct RPC/import writes just because a UI button is hidden. Internal lifecycle writes use a module-private in-process capability object, not a user-supplied boolean context flag.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Prefer straightforward ORM, domain language, explicit sections, small methods, readable validation messages and stable XML IDs. A maintainer must be able to modify a field, validation, action or view manually without reverse-engineering a framework.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain business ownership, compatibility, security or non-obvious Odoo behavior. Do not narrate obvious Python/XML syntax.

## HARD GATE 14 — CODEX RETRY LIMIT

If Codex is explicitly requested later for a proven runtime defect: maximum **3 bounded repair cycles**. Each cycle must state one root cause, affected files, allowed change and validation evidence. No nested Codex, no architecture changes, no repeated blind retry. Stop after the limit with evidence.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`FLEETONE_LICENSE_CERT_ENTERPRISE_COMPLETENESS_MATRIX.md` separately records source/static, prepared tests, runtime install, upgrade, security smoke and production acceptance. Source/static PASS must never be rewritten as runtime completion.

