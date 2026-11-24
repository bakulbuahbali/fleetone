
# FleetOne Reporting — Enterprise Development Guardrail

This document is a **hard gate**. Syntax PASS, XML PASS, static PASS, or an isolated test PASS never overrides a failed preservation, ownership, security, UX, business, or runtime gate.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

- Project: FleetOne standalone.
- Addon: `fleetone_reporting`, #36 of 40.
- Target: Odoo 19 Community.
- Authoritative implementation baseline: the latest user-supplied FleetOne composite; every file whose **basename begins with a digit** is excluded as a backup.
- Functional blueprint: FleetWise Documentation Version 6 plus the published FleetOne addon order and predecessor contracts.
- Allowed dependencies: Odoo core and FleetOne #1–#35 only.
- Forbidden dependencies: `fleetone_dashboard` #37, #38–#40, Core247, or any reverse dependency.
- Runtime claims require separate real Odoo registry/database evidence.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Codex may only be a bounded implementation worker after architecture and acceptance criteria are fixed. It may repair a source-proven defect but may not redesign reporting ownership, remove a report domain, replace fixed adapters with arbitrary dynamic execution, weaken security, or decide a feature is unnecessary.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Preserve the active original Tracker History Reporting fields/methods/payload contract, Tracker Unit nine-key payload, Tracker Rate Reporting Bridge model/fields/methods/12-key builder values, and historical ACL external ID. Tutorial-only scaffolds are not promoted as business ownership. Non-digit design intent is reconciled with current owner boundaries rather than silently discarded.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Completion requires cross-domain coverage, stable lineage, repeatable/idempotent aggregation, company isolation, immutable evidence, secured drill-down, KPI trends, scheduling, PDF/CSV output, professional views, documentation, and real runtime acceptance. Green unit tests alone are insufficient.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

`FLEETONE_REPORTING_FULL_STRUCTURAL_INVENTORY.md` records baseline decisions, owned models, transients, integrations, security assets, views, reports, data, tests, and validators.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Report catalog, run workflow, immutable facts, filters, schedules, KPIs, Tracker bridge, settings, and three adapter domains are separated into focused files. Adapter methods use explicit business names. Small helpers are transparent and editable; no meta-framework is introduced.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Report and Run forms use lifecycle statusbars, contextual header actions, smart buttons, body actions, clear scope/evidence sections, and analytical One2many rows with source drill-down. KPI and Schedule forms expose operational actions and history.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every independently browsed owned persistent model has an explicit Search/List/Form contract documented in `FLEETONE_REPORTING_UI_UX_MATRIX.md`; analytical evidence adds Pivot/Graph where useful.

## HARD GATE 8 — SEARCH VIEW WAJIB

All eight owned persistent models have dedicated search views with meaningful fields, filters, and group-by options. No model depends only on a generic search view.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Lists surface identifiers, operational state, dates, company context, meaningful measures, exceptions, totals, optional columns, decorations, and row actions where useful. They are not generic two-column CRUD lists.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

Backend group checks, company record rules, immutable evidence guards, Report Run create-evidence anti-forgery, protected Catalog/Schedule/Run lifecycle writes, cross-company Unit/Driver/User constraints, role-governed Tracker bridge opt-out/rebuild, and secured source drill-down are authoritative. Hidden buttons are never treated as security. Analytical source reads are bounded and company-scoped; source drill-down is non-sudo.

## HARD GATE 11 — DATABASE IDENTIFIER & ORM NAMING SAFETY

No implicit long Many2many identifiers: every Reporting-owned Many2many uses a short explicit relation name. Identifiers must remain within PostgreSQL's 63-byte limit. Odoo ORM classes use one ORM base per model class. Legacy `_sql_constraints` is forbidden; supported constraints use `models.Constraint` plus Python backstops where nullable dimensions matter.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Use descriptive model/field/method names, explicit dispatch dictionaries, short helpers, typed business comments, normal Odoo conventions, and readable domains. Avoid clever reflection when an explicit business mapping is clearer.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain owner boundaries, security rationale, immutable-evidence decisions, preserved compatibility contracts, and why the Tracker bridge is idempotent. Comments must not narrate obvious syntax.

## HARD GATE 14 — CODEX RETRY LIMIT

For each **proven runtime failure class**, Codex gets at most two bounded correction cycles. It must read complete evidence and repair all candidate-owned root causes in one pass. After two failed cycles, stop. Never create a retry loop or patch random symptoms indefinitely.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`FLEETONE_REPORTING_ENTERPRISE_COMPLETENESS_MATRIX.md` is mandatory. Source may be declared ready for runtime only after all non-runtime rows are satisfied. Production/move-ready status still requires real install, upgrade, test, view compilation, report rendering, cron, and security evidence.


