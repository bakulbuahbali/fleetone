# FleetOne Meter — Enterprise Development Guardrail

This document is a **hard gate**, not advisory documentation, for addon `fleetone_meter` (#12) on Odoo 19 Community.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

Before any implementation, repair, or review, prove all of the following:

- **PROJECT:** FleetOne standalone.
- **ADDON:** `fleetone_meter`, development order #12.
- **TARGET:** Odoo 19 Community.
- **AUTHORITATIVE BASELINE:** active FleetOne source supplied by the user plus FleetWise Documentation Version 6; every basename beginning with digit `0` is backup/history and is excluded.
- **PRESERVATION RULE:** no silent loss of active model, field, method, view intent, security intent, workflow, or predecessor handoff.
- **ALLOWED CHANGE:** Odoo 19 compatibility, consolidation without loss, enterprise hardening, professional UI/UX, backend security, tests, and named-owner reconciliation.
- **FORBIDDEN CHANGE:** Core247 dependency/integration, reverse dependency on addons #13-#40, parallel Unit Master, hidden feature deletion, or weakening backend controls to make UI/tests pass.
- **CURRENT VERIFIED STATUS:** source/static validation and real Windows Odoo runtime are separate gates.

If any item above is unclear, implementation must not proceed.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Architecture, model ownership, preservation decisions, dependency direction, UI/UX expectations, and acceptance criteria are determined before Codex is ever used. Codex may only implement a bounded, explicitly identified repair. For this full build, **CODEX_EXECUTED: NO**.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

The active Meter bridge and all historical Meter contracts handed off by `fleetone_vehicle` are preserved or reconciled by named ownership. The canonical identities `fleetone.vehicle.meter`, `fleetone.vehicle.meter.line`, and `fleetone.wiz.create.new.meter` remain executable. The active Tracker bridge fields/methods remain available. No old contract may be silently replaced by a reduced parallel model.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Passing syntax, XML parsing, static validation, or tests is not equivalent to enterprise completion. Completion also requires ownership clarity, workflows, evidence immutability, backend security, professional views, searches, actions, reporting surface, predecessor integration, downstream contracts, and runtime validation on the user's actual Odoo environment.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

Maintain an inventory of persistent models, transient models, extensions, fields, methods, views, actions, menus, ACLs, record rules, tests, and handoff contracts. Any removal requires an explicit preservation decision.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Code is split by business responsibility: Meter Master, Meter Reading, Meter Replacement, Rules, integrations, settings, and wizards. Business methods use descriptive names, limited responsibility, clear sections, and ordinary Python/Odoo structures that can be edited manually.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Operational forms must provide clear title, lifecycle/statusbar where relevant, contextual action buttons, smart buttons for related evidence, meaningful grouped fields, notebook pages, protected immutable evidence, and useful One2many navigation. CRUD-only forms are insufficient for core Meter models.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every user-facing persistent model has an explicit UI decision documented in `FLEETONE_METER_UI_UX_MATRIX.md`. Extensions to Unit, Tracker, Documents, Settings, and transfer workflow must expose only operations that backend security actually permits.

## HARD GATE 8 — SEARCH VIEW WAJIB

Every user-facing persistent Meter model must have a dedicated search view. Odoo 19 search-view `<group>` elements must not use legacy attributes such as `expand` or `string`.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

List views expose operational identifiers, Unit/company context, state, current/effective readings, dates, validation status, and relevant sums/decorations where useful. Important evidence must be navigable without opening records one by one.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

Invisible/read-only UI is never an authorization boundary. ACLs, company record rules, method-level role checks, controlled lifecycle methods, immutable Posted/Void evidence, immutable replacement evidence, and unforgeable in-process tokens enforce the backend contract. Internal synchronization may use narrowly scoped elevated access only after the initiating FleetOne operation has been authorized.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Prefer explicit domains, named helpers, descriptive variables, stable source sections, normal Odoo APIs, and concise field help. Avoid compressed metaprogramming or clever abstractions that make manual maintenance difficult.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain **why** a security boundary, continuity formula, ownership decision, or integration rule exists. Comments must not merely restate obvious code.

## HARD GATE 14 — CODEX RETRY LIMIT

Codex is not an endless repair loop. If later runtime evidence proves a defect and the user explicitly chooses Codex, one bounded repair task may be attempted with at most **3 evidence-driven implementation iterations**. Each retry must address a concrete root cause. After the limit, stop and return architecture/runtime evidence for human review rather than simplifying functionality.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`FLEETONE_METER_ENTERPRISE_COMPLETENESS_MATRIX.md` is mandatory. Every row must state implementation and verification status. Source/static PASS must never be relabeled runtime PASS.

## Runtime truth boundary

The deliverable may state `SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES` after deterministic source/static gates pass. Until actual Odoo installation/upgrade and Odoo tests run on the target Windows instance, it must continue to state:

- `RUNTIME_EXECUTED: NO`
- `WINDOWS_ODOO_INSTALL_VALIDATED: NO`
- `ODOO_TESTS_EXECUTED: NO`

