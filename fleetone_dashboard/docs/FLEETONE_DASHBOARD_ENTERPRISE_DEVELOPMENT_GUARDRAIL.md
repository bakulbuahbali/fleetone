# FleetOne Dashboard — Enterprise Development Guardrail

This document is a **hard gate**. Syntax PASS, XML PASS, static PASS, prepared tests, or
an attractive OWL screen cannot override a failed ownership, preservation, security,
UI/UX, database-safety, or runtime gate.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

PROJECT=FleetOne standalone; ADDON=`fleetone_dashboard`; ORDER=#37/40; TARGET=Odoo 19
Community; AUTHORITATIVE_SOURCE=latest supplied FleetOne composite; FUNCTIONAL_BLUEPRINT=
FleetWise Documentation Version 6; BACKUPS=every basename beginning with a digit is
excluded; PREDECESSORS=#1–#36; LATER_DEPENDENCIES=#38+ forbidden; CORE247=forbidden;
RUNTIME_STATUS=must be proven separately.

Dashboard #37 owns **visualization/presentation**, not predecessor business facts. Reporting
#36 owns governed report facts/KPI snapshots, Alerts #35 owns alert lifecycle, Tracker #11
owns tracking facts, and their source models remain authoritative.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Codex is a bounded implementation worker only. It may repair a source-proven Dashboard
runtime defect after architecture is fixed. It may not redesign ownership, remove
preserved Tracker contracts, substitute generic dynamic-code engines, weaken security,
add #38+ dependencies, patch predecessors without evidence, or retry indefinitely.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Preserve the active `fleetone.tracker.unit._prepare_dashboard_bridge_payload()` method and
all eight original payload keys. Preserve the original
`fleetone.tracker.rate.dashboard.bridge` identity, twelve original fields,
`_compute_average_should_have_earned()` and `rebuild_snapshot()`. Preserve historical ACL
XML ID `access_fleetone_dashboard_fleetone_dashboard`. The invalid active import
`tracker_rate_dashboard_bridge.py` is corrected to an Odoo-valid module import without
losing the bridge. Commented tutorial controller/demo/templates are not treated as
business functionality.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Completeness requires real Workspaces, fixed-source KPI Tiles, trend/evidence snapshots,
refresh evidence, personal views, multi-company scope, Reporting/Alerts integration,
Tracker bridge preservation, client-action visualization, meaningful drill-down,
exports, scheduled refresh, professional native views, backend security, documentation,
and later runtime acceptance.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

`FLEETONE_DASHBOARD_FULL_STRUCTURAL_INVENTORY.md` inventories the active baseline, final
owned models, extensions, wizards, UI/assets, security, reports, tests, validators and all
KEEP/KEEP_AND_HARDEN/REWRITE/DEFER decisions.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Workspace, Tile, Metric Snapshot, Refresh Run, Saved View, Tracker bridge, settings,
wizards, OWL client, security and reports are split by responsibility. Fixed adapters
are explicit Python branches. No meta-framework, dynamic model execution language or
opaque mega-file is allowed.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Workspace uses Draft→Active→Archived statusbar, Activate/Archive/Restore, Open Dashboard,
Refresh, Print, smart buttons and editable Tile One2many with row drill-down. Tile forms
separate presentation, fixed source, trend/target and threshold configuration. Evidence
forms are read-only and have navigation actions. Tracker bridge has rebuild and source
fact navigation.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every independently browsed persistent model has explicit Search/List/Form coverage.
Metric Snapshot, Refresh Run and Tracker Revenue Dashboard additionally expose native
Pivot/Graph analysis. The OWL command center is additive and does not replace maintainable
native views.

## HARD GATE 8 — SEARCH VIEW WAJIB

All six owned persistent models have dedicated Odoo 19 Search Views with business fields,
operational filters and plain `<group>` group-by containers.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Lists use Odoo 19 `<list>`, useful identifiers, state/status badges, dates, measures,
company context, optional evidence columns and real row actions. Immutable evidence lists
are create/edit/delete disabled.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

Invisible/disabled buttons are not authorization. ACLs, company rules and backend group
checks are authoritative. Metric Snapshot and Refresh Run creation is internal-token only.
Tracker Dashboard bridge evidence is generated through the controlled rebuild service.
Aggregate services may use bounded sudo only after company validation; source/report/alert
drill-down returns normal non-sudo actions and predecessor ACLs still apply.

## HARD GATE 11 — DATABASE IDENTIFIER & ORM NAMING SAFETY

Legacy `_sql_constraints` is forbidden. Use Odoo 19 `models.Constraint`. Explicit
Many2many relation names must remain under PostgreSQL's 63-byte identifier ceiling.
Duplicate XML IDs, unsafe multiple ORM bases, Odoo 19 `<tree>`, malformed Search `<group>`
attributes, later-addon dependencies and predecessor-owner redefinition fail closed.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Readable method names, shallow helpers, explicit selections, stable XML IDs, direct ORM,
short source adapters and ordinary QWeb/OWL patterns are required. Arbitrary `safe_eval`,
dynamic imports, user-provided model names or Python execution are forbidden.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain ownership boundaries, private internal evidence paths, bounded sudo,
original Tracker compatibility, idempotent bridge rebuilds and non-obvious Odoo choices.
Comments do not narrate obvious syntax.

## HARD GATE 14 — CODEX RETRY LIMIT

A proven runtime defect family gets at most **two bounded correction cycles**. Each cycle
must consume the earliest exact traceback, modify only the Dashboard candidate, preserve
all gates, rerun deterministic validation and stop after cycle two if unresolved. Nested
Codex and endless retries are forbidden.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`FLEETONE_DASHBOARD_ENTERPRISE_COMPLETENESS_MATRIX.md` separates source/static readiness
from fresh install, upgrade, OWL rendering, scheduler, PDF/CSV, security and workflow
acceptance. `SOURCE_STATIC_VALIDATION: PASS` is never a runtime claim.

