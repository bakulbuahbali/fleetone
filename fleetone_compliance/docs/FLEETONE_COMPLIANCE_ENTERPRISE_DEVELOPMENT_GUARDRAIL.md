# FleetOne Compliance — Enterprise Development Guardrail

## Mission and immutable boundary

Build `fleetone_compliance` as FleetOne standalone addon **#34** for Odoo 19
Community. The latest supplied FleetOne composite is authoritative source context;
every basename beginning with a digit is backup and excluded. FleetWise
Documentation Version 6 is the functional blueprint. Addon #34 may consume
predecessors #1–#33 but may never depend on #35 or later. Compliance orchestrates
source evidence without stealing lifecycle ownership from predecessor domains.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

PROJECT=FleetOne standalone; ADDON=`fleetone_compliance`; ORDER=#34;
TARGET=Odoo 19 CE; BLUEPRINT=FleetWise V6; AUTHORITATIVE_SOURCE=latest supplied
FleetOne composite; PREDECESSORS=#1–#33; LATER_DEPENDENCIES=FORBIDDEN;
CORE247_DEPENDENCY=FORBIDDEN; RUNTIME_ACCEPTANCE=SEPARATE.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Architecture, ownership, dependencies, security and acceptance criteria are fixed
before Codex work. Codex may only implement a bounded, source-proven correction.
It may not redesign ownership, remove functions to pass tests, invent a parallel
compliance source system, weaken security, or pull later addons backward.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Preserve the active Tracker method `_prepare_compliance_bridge_payload()` and its
exact seven keys: `tracker_unit_id`, `vehicle_id`, `company_id`, `status`,
`tracker_enabled`, `history_count`, `current_location_id`. Preserve historical ACL
XML ID `access_fleetone_compliance_fleetone_compliance`. Reconcile the original
structural intent for Category, Requirement, Checklist, Task, Audit, Audit Line,
Finding/Violation, Incident, Policy, Certification, Settings, Vehicle and Employee
extensions. Tutorial controller/demo/scaffold is not business capability and is
rejected with reason rather than preserved as fake functionality.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Completeness requires usable governance workflows, owner-safe evidence evaluation,
per-check audit evidence, corrective action, incident provenance, policy versioning,
certification lifecycle, immutable events, multi-company security, professional UI,
reports, scheduling, predecessor navigation, documentation and deterministic source
validation. A test count alone is never proof of completeness.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

`FLEETONE_COMPLIANCE_FULL_STRUCTURAL_INVENTORY.md` inventories every owned model,
wizard, predecessor extension, security/data/view/report/test/validator family and
explicit ownership decision.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Business responsibilities live in focused files with direct ORM code and named
methods. There is no giant generated service layer, arbitrary metaprogramming or
hidden dynamic rule engine. Model and wizard code is formatted for manual editing,
with meaningful module/method docstrings around non-obvious ownership/security logic.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Operational forms follow business sequence: identity/context → target/schedule →
workflow/evidence → analysis/results → history. Header lifecycle buttons and real
statusbars are backed by backend methods. Smart buttons and body actions navigate to
real records. Audit One2many rows expose actual auditor actions, not decorative UI.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every owned persistent model has an explicit Search/List/Form decision. Task, Audit,
Finding and other operational models receive Kanban/Calendar/Pivot/Graph only where
useful. Read-only evidence remains visibly non-destructive. See the UI/UX Matrix.

## HARD GATE 8 — SEARCH VIEW WAJIB

Every independently browsable owned persistent model has a dedicated Odoo 19 Search
View with operational fields, filters and plain `<group>` group-by containers.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Lists use Odoo 19 `<list>`, meaningful identifiers, target/date/state columns,
badges/decorations, optional detail columns and row actions where operationally
justified. Immutable evidence lists do not expose destructive edits.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

Invisible/readonly UI expressions are usability only. ACLs, record rules and backend
action/write guards remain authoritative. Protected lifecycle/evidence fields reject
forged writes; events are immutable; cross-company targets fail closed. Elevated
access is narrow, validated and never a generic permission engine.

## HARD GATE 11 — DATABASE IDENTIFIER & ORM NAMING SAFETY

- legacy `_sql_constraints` is forbidden; use `models.Constraint`;
- PostgreSQL identifiers must remain within 63 bytes;
- Many2many relation names are explicit and short;
- Odoo ORM model classes may not use unsafe extra Python bases;
- duplicate model ownership and duplicate XML IDs fail closed;
- Odoo 19 Search `<group>` uses no legacy presentation attributes;
- inline One2many/Many2many fields and object buttons must resolve against the child comodel.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Use explicit fields, readable validations, named workflow methods, shallow helpers and
stable XML IDs. Business state changes happen through named actions. Dynamic `eval`,
`exec`, arbitrary domain execution and opaque generated frameworks are forbidden.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments/docstrings explain ownership boundaries, immutable evidence, predecessor
compatibility, checklist expansion and narrowly bounded elevated access. Comments do
not merely restate obvious Python/XML syntax.

## HARD GATE 14 — CODEX RETRY LIMIT

For one proven runtime failure family, Codex is limited to **two bounded correction
cycles**. Each cycle must consume exact evidence, fix the root-cause family, preserve
all prior hardening and rerun the same deterministic gates. After two failed cycles,
STOP and report blockers. Nested Codex and endless retries are forbidden.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`FLEETONE_COMPLIANCE_ENTERPRISE_COMPLETENESS_MATRIX.md` separates source completeness
from Odoo/Windows runtime acceptance. `SOURCE_STATIC_VALIDATION: PASS` never means
installation, upgrade, security, workflow, cron, report or production acceptance.

