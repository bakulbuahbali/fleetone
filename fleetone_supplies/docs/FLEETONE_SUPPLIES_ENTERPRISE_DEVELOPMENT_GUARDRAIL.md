
# FleetOne Supplies — Enterprise Development Guardrail

This document is a **HARD GATE**. Syntax PASS, static PASS or isolated test PASS cannot override a failed business, preservation, security, UI or runtime gate. The user's numbering intentionally skips Hard Gate 11; no new Gate 11 is invented.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

- PROJECT: FleetOne standalone
- ADDON: `fleetone_supplies` #17
- TARGET: Odoo 19 Community
- AUTHORITATIVE BASELINE: current active uploaded FleetOne source + completed predecessor contracts + FleetWise Documentation Version 6
- BACKUP EXCLUSION: every file whose basename begins with digit `0`
- PUBLISHED OWNER: non-Repair-Order Supplies Inventory Transaction
- IMMEDIATE PREDECESSOR: completed `fleetone_transfer` #16
- DIRECT CONTRACTS CONSUMED: Base, Vehicle, Component, Inventory, Driver, Cost and Odoo Stock/HR/Fleet
- PRESERVATION RULE: no meaningful active model/field/method/XML ID/ACL/business intent may silently disappear
- ALLOWED CHANGE: Odoo 19 compatibility; implement missing business engine; no-loss reconciliation; security hardening; enterprise UI/report/testing; human-readable refactoring
- FORBIDDEN CHANGE: Core247 coupling; #18+ dependency; parallel Product/Part/Employee/Unit/Stock ledger; direct Quant mutation; Repair/Purchase/Tire ownership; fake runtime claims
- CURRENT VERIFIED STATUS: source/static PASS only; Windows Odoo runtime not executed

`fleetone_transfer` is not declared as a direct dependency because Supplies consumes no Transfer-owned API. Its completed predecessor role is respected through shared canonical Inventory/Odoo Stock contracts, not artificial coupling.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Codex is a **bounded implementation worker** only: **not architect, not simplifier, not autonomous retry engine**. ChatGPT fixes architecture, model ownership, preservation rules, security boundary, UI matrix and acceptance criteria first. Codex may implement one explicitly proven defect only within those bounds. It may not delete/simplify/move models, fields, methods, views, security, dependencies or business behavior to obtain a green test.

This Direct Full Addon Build was produced without executing Codex.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Inventory all active addon artifacts after backup exclusion. The original addon has 12 active files, 0 executable Supplies ORM identities and one historical ACL ID, but its active manifest/design document defines meaningful enterprise intent: non-RO employee/vehicle issue, stock picking/moves, Department/analytic tags, chatter, User/Manager/Auditor security, List/Form/Kanban/Search/Pivot/Graph, Issue Note and tests.

Every meaningful intent must be **KEEP**, **KEEP_AND_HARDEN**, **MERGE_WITHOUT_LOSS**, **MOVE_TO_NAMED_OWNER**, **DEFER_WITH_CONTRACT**, or **REJECT_WITH_REASON**. The preservation matrix records every decision. The historical ACL XML ID is preserved on the real header. Commented public tutorial routes are explicitly rejected, not silently lost.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Enterprise completion requires FleetWise business semantics, owner integrity, real stock authority, immutable evidence, cost semantics, recipient/location/company integrity, security, professional UI, analytics, printable evidence, maintainable code, tests, documentation and actual runtime acceptance. A test suite cannot compensate for a shallow business implementation.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

`FLEETONE_SUPPLIES_FULL_STRUCTURAL_INVENTORY.md` is mandatory and fail-closed. It inventories original active files/contracts, corrected model identities/extensions, security, data, UI, reports, tests and named-owner exclusions.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Use focused responsibility files:

- `supplies_transaction.py` — header/workflow/posting/finalization/navigation;
- `supplies_transaction_line.py` — line validation/readiness/posting evidence;
- `supplies_config.py` — company/settings policy;
- `stock_move_bridge.py` — Odoo Stock traceability protection;
- `employee_extensions.py`, `vehicle_extensions.py`, `part_extensions.py` — history navigation only;
- security, views, reports, tests and docs remain separate.

Avoid dynamic ACL factories, giant generated classes, hidden metaprogramming and unnecessary abstraction. Methods must remain understandable and manually editable by an Odoo developer.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

The form follows actual operator flow. Header buttons reflect real lifecycle transitions. Recipient/Unit/Department/Cost Code and stock control are grouped logically. Parts are the primary work area. Posting evidence is separated from Draft input. Chatter is retained. Smart/body/One2many buttons exist only for useful backend operations. Kanban and analysis are business-oriented, not decoration.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

`FLEETONE_SUPPLIES_UI_UX_MATRIX.md` must classify every user-facing model/extension for List, Form, Search, Kanban/Pivot/Graph, Action Button, Statusbar, Smart Button, Body Button and One2many Button, including reason for N/A.

## HARD GATE 8 — SEARCH VIEW WAJIB

Both independently browsed Supplies models have explicit Search views. Header search covers document, employee, Unit, Department, Cost Code, source, purpose/reference and lifecycle filters/groupings. Line search covers transaction, recipient, Unit, Department, Cost Code, Part, analytic tags and source.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Odoo 19 `<list>` is mandatory. Header list exposes date/document/recipient/Unit/Department/source/totals/state/responsibility. Line list exposes transaction/recipient/context/Part/tags/source/requested/actual quantity and controlled cost evidence. State decorations, totals and optional columns support decisions without exposing technical noise.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

Dedicated Supplies Viewer/User/Auditor/Manager roles are the business permission layer and imply matching Inventory roles. Generic Inventory users are not automatically Supplies operators. ACLs, company/supporting record rules, backend group checks, state guards, module-private in-process capability tokens and immutable predecessor ledger are authoritative regardless of UI visibility.

No production Supplies model may use broad `sudo()`. No user-supplied boolean context may bypass lifecycle/stock evidence protection. Completed Stock/posted ledger evidence must not be destructively cancelled or rewritten.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Prefer explicit Odoo ORM, named helpers, conventional imports, readable field groups, stable external IDs and short business validations. Preserve predecessor APIs rather than bypassing them. Avoid raw SQL for normal business behavior and avoid clever generic frameworks that make manual changes difficult.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain **why**: FleetWise meaning, model ownership, Stock/ledger authority, security capability boundaries, reservation/concurrency behavior, stale-readiness invalidation or intentional owner deferral. Comments must not narrate obvious Python/XML syntax.

## HARD GATE 14 — CODEX RETRY LIMIT

Any future Codex repair is limited to **one bounded implementation attempt for one proven defect**. Before execution, the task must name root cause, exact affected files, allowed changes, forbidden changes and acceptance evidence. If the attempt fails, the defect returns to ChatGPT root-cause/architecture review before any new Codex instruction. Nested Codex, speculative patch loops, broad redesign, endless retries and manufactured PASS markers are forbidden.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`FLEETONE_SUPPLIES_ENTERPRISE_COMPLETENESS_MATRIX.md` separately tracks preservation, FleetWise parity, ownership, dependency direction, Odoo 19 compatibility, UI/UX, security, Stock authority, cost semantics, evidence, tests, static validation and runtime status. **Source/static PASS is never runtime PASS.**

