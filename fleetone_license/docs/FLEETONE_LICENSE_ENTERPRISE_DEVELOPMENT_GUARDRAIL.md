# FleetOne License — Enterprise Development Guardrail

This document is a **hard gate** for every change to `fleetone_license`.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

Before implementation, all of these must be explicit:

- PROJECT: FleetOne standalone.
- ADDON: `fleetone_license`, addon #9.
- TARGET: Odoo 19 Community.
- AUTHORITATIVE BASELINE: active source from the supplied full FleetOne export,
  excluding every basename beginning with digit `0`.
- FUNCTIONAL BLUEPRINT: FleetWise Documentation Version 6, especially Unit
  License & Permit and License Type behavior.
- PREDECESSOR CONTRACT: completed addons #1–#8, especially the License Type and
  vehicle-document handoff from `fleetone_license_cert`.
- PRESERVATION RULE: no active model, field, method or business intent may
  disappear silently.
- FORBIDDEN CHANGE: no Core247 dependency, no duplicate Unit master, no
  duplicate License Type, no parallel employee licensing engine, no dependency
  on later FleetOne addons.
- CURRENT VERIFIED STATUS: source/static only until real Odoo runtime evidence
  exists.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Codex may only implement a bounded defect/fix after architecture and acceptance
criteria are already written. It may not redesign scope, ownership, dependency,
model identity or business workflow.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Every active original #9 field/method/model contract must be kept, hardened,
merged without loss, moved to a named owner, or explicitly rejected with a
recorded reason. Digit-prefixed backup files are excluded by user instruction.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Syntax, static validation and unit tests are evidence, not completion.
Enterprise completion also requires real install/upgrade, security smoke,
workflow smoke, data preservation and business acceptance.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

Inventory files, import graph, models, inherited models, fields, methods,
constraints, ACLs, rules, views, actions, menus, crons, sequences and handoffs
before changing ownership.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Separate canonical shared model, specialized models, compatibility adapters,
model extensions, wizards, security, data and views. Avoid giant anonymous
files and magic behavior.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Operational forms require semantic headers, lifecycle status, primary actions,
smart navigation, grouped business information, evidence visibility and clear
read-only identity fields.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every independently operated persistent model must have an explicit UI decision:
form/list/search/action/menu or a documented reason for being compatibility-only.

## HARD GATE 8 — SEARCH VIEW WAJIB

Every independently browsed operational model must have a dedicated search view
with practical fields, filters and grouping. Search domains may not use
unsearchable non-stored computed fields.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Lists must expose operational identifiers, Unit/type, expiry, workflow and
compliance state; use Odoo 19 `<list>` and meaningful badges/decorations.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

Invisible/read-only buttons do not authorize anything. Backend model methods,
ACLs, record rules and protected lifecycle/identity writes are authoritative.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Prefer readable model files, short business helpers, explicit names, consistent
exceptions, no generated obfuscation and no unnecessary indirection.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain ownership, business invariants and non-obvious compatibility
decisions. Do not narrate obvious Python/XML syntax.

## HARD GATE 14 — CODEX RETRY LIMIT

Maximum three bounded Codex repair attempts for one clearly defined defect.
After that, stop and return to root-cause/architecture review. Codex is not an
endless retry engine.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

Final delivery must carry a matrix separating source PASS, prepared tests,
runtime PENDING/PASS, business UAT and downstream integration boundaries.

**Hard Gate 11 is intentionally absent because the user's canonical numbering
jumps from 10 to 12. It must not be invented or renumbered.**

