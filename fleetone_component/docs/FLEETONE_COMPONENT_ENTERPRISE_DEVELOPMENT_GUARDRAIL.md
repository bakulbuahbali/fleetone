# FleetOne Component — Enterprise Development Guardrail

## Mission and permanent boundary

Build `fleetone_component` as addon #6 of standalone FleetOne for Odoo 19 Community. The authoritative implementation baseline is every original active `fleetone_component` file whose **basename does not start with `0`**. Basenames beginning with `0` are user backup files and are excluded. FleetWise Documentation Version 6 is the functional blueprint. The finished `fleetone_vehicle` addon is a predecessor contract, not a rewrite target.

- `FLEETONE_STANDALONE: YES`
- `CORE247_DEPENDENCY: FORBIDDEN`
- `FLEETWISE_V6: FUNCTIONAL_BLUEPRINT`
- `ORIGINAL_ACTIVE_SOURCE: AUTHORITATIVE`
- `FLEET_VEHICLE: SOLE_UNIT_MASTER`
- `RUNTIME_STATUS: MUST_BE_PROVEN_SEPARATELY`

The numbering follows the user's gate list exactly. **Hard Gate 11 is intentionally not invented.**

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

Before implementation establish PROJECT, ADDON, authoritative baseline, preservation rule, allowed changes, forbidden changes, predecessor status, and current verified status.

For this package: PROJECT=FleetOne; ADDON=`fleetone_component`; predecessors #1–#5 are Base, Security, Vendor, Cost, Vehicle; allowed changes are Odoo 19 compatibility, no-loss defect repair, named ownership reconciliation, security hardening, enterprise workflow/UI, tests and documentation; forbidden changes are silent feature deletion, a second vehicle master, reverse dependencies, Core247 coupling, future-owner engines, and false runtime claims.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Codex is a bounded implementation worker only. Architecture, ownership, lifecycle, security, UI, preservation requirements and acceptance criteria are established before Codex is allowed to edit. Codex may not decide that Component Registry, warranty, readings, attachments, events, legacy Vehicle handoff models, or any original field/method/view is unnecessary.

This direct full corrected build was produced without running Codex.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Inventory and preserve every active original model/extension, field, method, XML ID, action, menu, view, ACL ID, rule ID, group ID, sequence, activity type, cron, setting and integration helper. The corrected Vehicle handoff contracts `fleetone.vehicle.component.type` and `fleetone.vehicle.component` are owned here. Removal or ownership change must be explicit in the Master Model Registry.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

A green test suite does not define completion. Completion also requires FleetWise parity, feature preservation, lifecycle correctness, data integrity, backend security, professional usability, dependency direction, upgrade-safe packaging, and separate real Odoo runtime acceptance.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

`docs/FLEETONE_COMPONENT_FULL_STRUCTURAL_INVENTORY.md` and `docs/FLEETONE_COMPONENT_ORIGINAL_CONTRACT_INVENTORY.md` are mandatory. The deterministic validator compares original model/field/method/XML-ID/ACL-ID contracts against the corrected source.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Keep configuration masters in their existing focused model files. Put controlled lifecycle logic in `component_registry_enterprise.py`, immutable event controls in `component_event_enterprise.py`, reading controls in `component_meter_enterprise.py`, standard-Odoo bridges in `integration_enterprise.py`, and Unit derived-component logic in `fleet_vehicle_component_enterprise.py`. Wizards are separate, small transient models. Avoid hidden metaprogramming and giant generic service frameworks.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Forms must support real operations. Component Registry uses a real lifecycle statusbar, meaningful header actions, smart buttons, logical tabs, archive ribbon, warranty/usage information, a body button for new readings, and One2many row actions. Buttons exist only when backed by real model operations.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every browsed Component model and every inherited standard model has its UI responsibility documented in `docs/FLEETONE_COMPONENT_UI_UX_MATRIX.md`. Compatibility façades are explicitly API-only so they do not create parallel menus or duplicated business entry points.

## HARD GATE 8 — SEARCH VIEW WAJIB

Every independently browsed persistent Component model—Category, Brand, Model, Template, Registry, Event, Warranty, Meter and Attachment—must have a search view. Search views must include useful identifiers plus business filters/groupings rather than empty scaffolds.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Use Odoo 19 `<list>`, sensible primary columns, optional detail columns, lifecycle/warranty badges where useful, stable ordering, archive visibility, and no editable historical lifecycle lists. Row Open buttons are used where in-context review improves usability.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

ACLs, allowed-company record rules and backend method checks are authoritative. Lifecycle fields cannot be changed through RPC/import merely because a button is hidden. Event and reading history is backend-immutable. Component-linked Stock/Maintenance operations require Component Installer authority. No generic `base.group_user` ACL grants Component access.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Prefer explicit ORM methods, small role helpers, readable validation messages, straightforward transaction flow, stable XML IDs, focused files and predictable naming. A maintainer should be able to change a warranty threshold, lifecycle validation or form section manually without reverse-engineering an abstraction layer.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain business ownership, security boundaries, FleetWise/Odoo differences or why a compatibility contract exists. Comments that only repeat Python/XML syntax are not useful and should not be added.

## HARD GATE 14 — CODEX RETRY LIMIT

If Codex is later used for a proven runtime defect, it is limited to **maximum three bounded repair cycles** for that task. Each cycle must identify the first proven root cause, repair related defects together, rerun the defined gate and stop if unresolved after cycle 3. No nested Codex, no architecture restart, no retry-until-green loop, and no fabricated PASS markers.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`docs/FLEETONE_COMPONENT_ENTERPRISE_COMPLETENESS_MATRIX.md` must separately report original preservation, FleetWise parity, model ownership, lifecycle/data integrity, UI/UX, security, tests, documentation, static validation and runtime. `SOURCE_STATIC_VALIDATION: PASS` can never be rewritten as `RUNTIME_VALIDATED: YES` without real Odoo evidence.




