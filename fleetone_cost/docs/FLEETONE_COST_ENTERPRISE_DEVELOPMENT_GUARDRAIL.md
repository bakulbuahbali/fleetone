# FleetOne Cost — Enterprise Development Guardrail

PROJECT: FleetOne
ADDON: `fleetone_cost` (#4)
TARGET: Odoo 19 Community
BASELINE: current active FleetOne source; every basename starting `0` is excluded
BLUEPRINT: FleetWise Documentation Version 6
PREDECESSORS: `fleetone_base`, `fleetone_security`, `fleetone_vendor`
ARCHITECTURE: standalone FleetOne; Core247 dependency forbidden
RUNTIME: must be proven separately

The numbering follows the user's exact list. Hard Gate 11 is intentionally not invented.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0
Establish project, addon, baseline, FleetWise target, preservation rule, allowed Odoo 19 corrections, forbidden silent deletion, dependency order, and verified runtime status before implementation.

## HARD GATE 1 — CODEX BUKAN ARCHITECT
Codex is only a bounded implementation worker. It may not redesign ownership, simplify features for test PASS, delete business entities, introduce Core247 coupling, or run an unbounded retry loop.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION
Inventory active models/extensions, fields, methods, XML IDs, ACL IDs, rules, data, sequences, cron, templates and downstream contracts. Canonical Odoo/Base replacements must be documented explicitly.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS
Tests are evidence only. Completeness also requires preservation, business semantics, integrity, security, usable UI, downstream compatibility and real runtime acceptance.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY
`docs/FLEETONE_COST_FULL_STRUCTURAL_INVENTORY.md` is mandatory.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE
Use focused Cost Code, Dimension, Analytics, Company/Settings, Fleet-log and Wizard files; explicit names; shallow helpers; stable XML IDs.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN
Forms support real work. Buttons/statusbars/smart buttons are semantic tools only. Native Odoo Fleet service/contract statusbars are reused, not duplicated.

## HARD GATE 7 — UI/UX MATRIX PER MODEL
Every model/extension is classified in `docs/FLEETONE_COST_UI_UX_MATRIX.md`.

## HARD GATE 8 — SEARCH VIEW WAJIB
Every independently browsed persistent Cost model has an explicit useful search view. Search `<group>` wrappers must follow Odoo 19 schema.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY
Use Odoo 19 `<list>`, sensible columns, amount totals, operational badges and optional detail columns.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI
ACL/rules/backend methods are authoritative. Analytics recompute/locking and alert sending are protected in Python, not only hidden in UI.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY
Prefer straightforward ORM, clear validation messages, explicit business methods and manually maintainable source.

## HARD GATE 13 — COMMENTS YANG BERGUNA
Comments explain business intent, ownership, compatibility or security; never narrate obvious syntax.

## HARD GATE 14 — CODEX RETRY LIMIT
If Codex is explicitly used later for a proven runtime defect: maximum 2 focused implementation attempts and at most 1 repetition of the same root cause, then STOP with evidence. No nested Codex.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX
`docs/FLEETONE_COST_ENTERPRISE_COMPLETENESS_MATRIX.md` separately tracks source/static, tests, runtime, upgrade and production acceptance.

