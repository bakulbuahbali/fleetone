# FleetOne Tracker — Enterprise Development Guardrail

This document is a **fail-closed hard gate** for addon `fleetone_tracker`.
Passing syntax or tests alone is not enterprise completion.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

- **PROJECT:** FleetOne standalone, Odoo 19 Community.
- **ADDON:** `fleetone_tracker`, development order #11.
- **AUTHORITATIVE BASELINE:** latest active FleetOne source supplied by the user, completed FleetOne addons #1–#10, and FleetWise Documentation Version 6.
- **ACTIVE SOURCE RULE:** any file whose basename begins with digit `0` is backup/history and is excluded from production and preservation counts.
- **PRESERVATION RULE:** active business capability is preserved unless an explicit ownership decision records why it moves or is rejected.
- **ALLOWED CHANGE:** Odoo 19 compatibility, hardening, enterprise completion, UI/UX completion, named-owner reconciliation, tests and documentation.
- **FORBIDDEN CHANGE:** Core247 integration, duplicate `fleet.vehicle` master, later-addon hard dependency, hidden feature deletion, Tool Tracker implementation in #11, authoritative meter engine in #11.
- **CURRENT VERIFIED STATUS:** source/static phase only; Windows Odoo runtime not executed by this build process.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Architecture and ownership decisions are fixed before implementation. Codex, if ever used,
is a bounded implementation worker only. It may not redesign, simplify, delete models/fields,
or move ownership to make a test pass. **Codex was not executed for this direct build.**

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

All active Tracker core fields/methods are preserved. The active source's Tool Tracker content
is not silently deleted: it is explicitly `MOVE_TO_NAMED_OWNER` to #30/#31. The tracker-device
contracts previously handed off by `fleetone_vehicle` are reclaimed in #11.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Completion requires ownership, data integrity, security, UX, workflow, search, lists,
downstream contracts, documentation and Odoo 19 source compatibility. Static/tests cannot
manufacture runtime acceptance.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

Inventory manifest, imports, models, inherited models, fields, methods, constraints, views,
actions, menus, ACLs, record rules, sequences, wizards, tests, XML IDs, backup files and
cross-addon contracts before changing ownership.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Keep one business responsibility per file where practical, explicit section headings,
readable helper names, small workflow primitives, transparent compatibility bridges, and no
obscure metaprogramming for ordinary business rules.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Persistent business models require clear title/status, grouped operational fields, useful
notebook sections, business action buttons, smart navigation and evidence One2many sections
when applicable. Tracker Master and History must feel like operating software, not raw ORM.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

`docs/FLEETONE_TRACKER_UI_UX_MATRIX.md` must account for all seven persistent Tracker-owned
models plus the `fleet.vehicle` integration and Transfer Unit wizard.

## HARD GATE 8 — SEARCH VIEW WAJIB

Every persistent Tracker-owned business model requires a dedicated Odoo 19 search view with
useful fields, filters and group-by filters. Search-view `<group>` containers must carry no
legacy attributes; this is an explicit runtime-prevention gate learned from prior FleetOne Odoo 19 testing.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Every persistent Tracker-owned business model requires a `<list>` view with operationally
useful columns, sensible ordering, optional columns, status/amount context where relevant,
and no legacy `<tree>` root.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

Backend ACL/rules and model guards are authoritative. Client context flags alone may never
bypass protected lifecycle/location/history/device operations. Record rules constrain allowed
companies. Immutable evidence is protected in Python, not merely readonly in XML.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Use consistent field/method ordering, explicit business terms, `_()` for user-facing messages,
normal line wrapping, predictable private helper naming and Odoo 19 ORM conventions.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain *why*: FleetWise ownership, security elevation, Odoo 19 adaptation,
append-only evidence, downstream ownership, or compatibility intent. Do not comment syntax
for its own sake.

## HARD GATE 14 — CODEX RETRY LIMIT

If runtime later exposes a defect and Codex is explicitly used: one outer Codex invocation,
maximum three bounded diagnose/fix/validate cycles, no nested Codex process, no architecture
regeneration, and unresolved blockers remain explicitly `NO` after cycle three.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`docs/FLEETONE_TRACKER_ENTERPRISE_COMPLETENESS_MATRIX.md` records source completeness across
preservation, FleetWise parity, models, fields, methods, constraints, security, workflows,
form/search/list UX, actions, configuration, downstream contracts, tests, documentation and
runtime status. Runtime remains `RUNTIME_NOT_EXECUTED` until actual Odoo execution proves it.

> The numbering intentionally follows the user's permanent list. **Hard Gate 11 is not invented.**

