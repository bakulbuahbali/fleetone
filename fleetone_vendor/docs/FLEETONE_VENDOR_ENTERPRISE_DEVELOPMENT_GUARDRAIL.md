
# FleetOne Vendor — Enterprise Development Guardrail

## Mission

Build `fleetone_vendor` as FleetOne addon #3 from the **original active
FleetOne source**, using FleetWise Documentation Version 6 as the functional
blueprint, for standalone Odoo 19 Community.

Permanent boundaries:

- `PROJECT: FleetOne`
- `ADDON: fleetone_vendor`
- `AUTHORITATIVE_BASELINE: original active source`
- `BACKUP_EXCLUSION: every basename starting with character 0`
- `PREDECESSORS: fleetone_base, fleetone_security`
- `LATER_FLEETONE_DEPENDENCY: FORBIDDEN`
- `CORE247_DEPENDENCY: FORBIDDEN`
- `CORE247_INTEGRATION: NOT_APPLICABLE`
- `RUNTIME_STATUS: must be proven separately`

The numbering below follows the user's exact list. **Hard Gate 11 is
intentionally not invented.**

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

Before implementation, identify PROJECT, ADDON, authoritative baseline,
preservation rule, allowed changes, forbidden changes, and current verified
status.  For this package, allowed changes are Odoo 19 compatibility,
documented defect correction, security/data-integrity hardening, professional
UI completion, tests, and no-loss maintainability improvements.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Codex is only a bounded implementation worker.  It may implement an established
contract but may not redesign FleetOne ownership, discard original business
entities, simplify away features, couple to Core247, or replace the original
baseline with an earlier rework.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Preserve every original active model, field, method, XML ID, ACL ID, action,
menu, view contract, data reference, sequence, cron, integration helper, and
downstream API unless a documented Odoo 19 correction is required.  The
baseline evidence is stored in `docs/original_active_inventory.json`.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Static/test PASS is not enterprise completion.  Completeness also requires
business parity, structural preservation, security, data integrity,
professional usability, dependency direction, documentation, and later real
Windows Odoo runtime acceptance.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

Maintain the original-versus-corrected model/field/method/XML-ID/ACL inventory
and fail closed if an original structural contract disappears.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Use focused files and explicit ownership.  Keep vendor governance, accounting
bridges, cron hooks, and ZIP-locator wizard separate rather than hiding the
business behavior inside a generic framework.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Forms must support real business work.  Buttons, smart buttons, statusbars, and
One2many row actions are added only when backed by a real operation.  Vendor
Compliance, Contract, and Service Rating use real workflows; simple reference
masters do not receive decorative statusbars.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every user-facing persistent model has its form/list/search/workflow decision
documented in `FLEETONE_VENDOR_UI_UX_MATRIX.md`.

## HARD GATE 8 — SEARCH VIEW WAJIB

Every independently browsed Vendor persistent model has a useful Search view:
Vendor, Contract, History, Price Level, Service Rating, Vendor Tax Code, Terms,
and ZIP Coverage.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Lists use Odoo 19 `<list>` syntax, useful business columns, appropriate optional
columns, state/archive decoration, sensible ordering, and no basic scaffold
grids.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

ACLs, record rules, and backend method authorization are authoritative.  No
button hiding may substitute for permission checks.  Public/portal users do not
receive Vendor backend ACLs.  Generic internal-user full CRUD is forbidden.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Prefer clear ORM methods, explicit validation messages, small helpers, stable
XML IDs, predictable model sections, and code a human maintainer can edit
without reverse-engineering a framework.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain business intent, security boundaries, ownership, compatibility
or Odoo-version decisions.  Comments that only restate Python/XML syntax are
not useful.

## HARD GATE 14 — CODEX RETRY LIMIT

Any future Codex source repair session is limited to **three bounded
repair/validation cycles**.  It must group failures by root cause, repair the
proven candidate-owned causes, and stop after the third cycle with explicit
blockers.  Nested Codex and infinite retries are forbidden.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`FLEETONE_VENDOR_ENTERPRISE_COMPLETENESS_MATRIX.md` separately tracks
preservation, FleetWise parity, source/Odoo 19 adaptation, UI/UX, security,
tests, documentation, static validation, and runtime status.  Source PASS never
means runtime PASS.

