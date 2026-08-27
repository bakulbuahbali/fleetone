# FleetOne Base — Enterprise Development Guardrail

## Mission

Build `fleetone_base` from the **original active FleetOne source** and FleetWise Documentation Version 6 into a standalone Odoo 19 Community enterprise foundation. Files whose basename starts with `0` are backups and are not an implementation baseline or a production deliverable.

Permanent project boundary for this addon:

- `FLEETONE_STANDALONE: YES`
- `CORE247_DEPENDENCY: FORBIDDEN`
- `CORE247_INTEGRATION: NOT_APPLICABLE`
- `ORIGINAL_ACTIVE_SOURCE: AUTHORITATIVE`
- `FLEETWISE_V6: FUNCTIONAL_BLUEPRINT`
- `RUNTIME_STATUS: MUST_BE_PROVEN_SEPARATELY`

The numbering below follows the user's exact gate list. **Hard Gate 11 is intentionally not invented.**

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

Before implementation, establish PROJECT, ADDON, authoritative baseline, preservation rule, allowed changes, forbidden changes, and current verified status. Stop rather than guess if identity is ambiguous.

For this package: PROJECT=FleetOne; ADDON=`fleetone_base`; baseline=original active source; blueprint=FleetWise V6; allowed changes=Odoo 19 compatibility, defect repair, security hardening, enterprise UI completion, tests, documentation, and no-loss human-friendly refactoring; forbidden changes=silent deletion, architecture replacement, Core247 coupling, later FleetOne dependency, and false runtime claims.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Codex is a bounded implementation worker. It may implement an already-established contract but may not redesign FleetOne, decide that an existing business entity is unnecessary, silently merge/move ownership, introduce a parallel engine, or use an older reworked FleetOne copy as the new truth.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Inventory and preserve every active model/extension/mixin/transient, field, method, XML ID, action, menu, view, ACL ID, rule, group, sequence, cron, mail template, data contract, and downstream helper. A removal is fail-closed unless explicitly documented and approved. The corrected source additionally scans later original FleetOne addons for direct references to Base contracts.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Tests are evidence, not the definition of completeness. Completion also requires feature preservation, business semantics, data integrity, security, professional usability, downstream contracts, documentation, and later real runtime acceptance.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

Maintain `docs/FLEETONE_BASE_FULL_STRUCTURAL_INVENTORY.md` with active source counts, model identities, fields, methods, XML/ACL evidence, additions, and preservation comparison.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Use small focused model files, explicit names, predictable sections, shallow helpers, readable validation, stable XML IDs, and clear separation between model, wizard, security, view, data, tests, scripts, and documentation.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Forms must support real work: clear title, business/control groups, logical tabs, archive visibility, no duplicate fields, and meaningful actions. Buttons are only added when backed by a real operation.

Action Button, Statusbar, Smart Button, body button, and One2many button are **semantic tools, not checklist decoration**. Highway Tax uses a real Create Monthly Rates action + smart button + One2many. Fleet Unit reuses Odoo Fleet's real statusbar instead of creating a fake one.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every user-facing model/extension must have its UI requirement and implemented evidence recorded in `docs/FLEETONE_BASE_UI_UX_MATRIX.md`. Non-browsable abstract mixins are documented as API-only.

## HARD GATE 8 — SEARCH VIEW WAJIB

Every independently browsed persistent Base master must have a useful search view with code/name plus relevant operational fields, filters, and group-by options.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Lists use Odoo 19 `<list>`, sensible columns, optional detail columns, business ordering, archive visibility when useful, and multi-edit only where the underlying operation is safe.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

ACLs, record rules, and backend method authorization are authoritative. Hidden buttons/groups never replace security. Destructive merge, Global Wizard, audit creation, company isolation, and sudo scope are explicitly reviewed and tested.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Prefer straightforward ORM code, explicit validation messages, limited helper depth, consistent naming, and code that can be manually maintained without reverse-engineering an abstraction framework.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain business intent, security boundaries, ownership, or non-obvious Odoo compatibility decisions. Do not keep generated commentary or comments that merely restate syntax.

## HARD GATE 14 — CODEX RETRY LIMIT

A Codex implementation session is limited to **three bounded source repair/validation cycles**. It must inventory remaining failures before each correction, fix related root causes together, and stop after cycle 3 with blockers. It must never launch nested Codex, never become an infinite retry loop, and never manufacture PASS markers.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`docs/FLEETONE_BASE_ENTERPRISE_COMPLETENESS_MATRIX.md` must separately track functional preservation, FleetWise parity, models/data, UI/UX, security, tests, documentation, static validation, and runtime status. Source PASS is not runtime PASS.
