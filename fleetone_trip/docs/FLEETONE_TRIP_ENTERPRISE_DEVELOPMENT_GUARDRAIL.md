



# FleetOne Trip — Enterprise Development Guardrail

## Mission
Build `fleetone_trip` as FleetOne standalone addon **#27** for Odoo 19 CE from
the latest supplied source, excluding every basename beginning with digit `0`.
FleetWise V6 is the functional reference; direct Trip-specific FleetWise parity
is limited to Pre Trip Inspection. Addon #27 may use #1–#26 and never #28+.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0
PROJECT=FleetOne standalone; ADDON=fleetone_trip; ORDER=#27; TARGET=Odoo 19 CE;
SOURCE=fleetone(20260821-063050).md; PREDECESSORS=#1–#26; LATER_DEPENDENCIES=FORBIDDEN.

## HARD GATE 1 — CODEX BUKAN ARCHITECT
Architecture, ownership, security and acceptance criteria are fixed here. If a
runtime defect later justifies Codex, Codex is a bounded implementation worker,
not architect, simplifier or unlimited retry engine.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION
Preserve `_prepare_trip_bridge_payload`, historical ACL XML ID and meaningful
Trip structure intent. Tutorial controller/demo/model comments are not business
capability. Do not mutate predecessor ownership to make Trip easier.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS
Completeness means lifecycle, assignment provenance, route/stops, inspections,
manifest, expense governance, tracker/meter evidence, KPI, immutable audit,
security, UI, reports, cron, maintainability and separate runtime acceptance.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY
Inventory active source, corrected owned models, extensions, transients,
security/data/views/reports/tests and every KEEP/REWRITE/DEFER/REJECT decision.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE
Separate responsibilities into focused Python/XML files. Prefer direct ORM and
named actions over metaprogramming, generic service frameworks or hidden eval.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN
Trip form follows operator flow: dispatch/resources → stops/manifest →
inspections/expenses → schedule/KPI/meter → tracker snapshots → controls/audit.
Buttons must call real backend methods.

## HARD GATE 7 — UI/UX MATRIX PER MODEL
Each independently browsed model receives an explicit List/Form/Search decision;
Trip gets Kanban/Calendar and analytical line/expense views where justified.

## HARD GATE 8 — SEARCH VIEW WAJIB
Every independently browsed owned persistent model has a dedicated Odoo 19
search view with useful filters/grouping and plain `<group>` containers.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY
Use Odoo 19 `<list>`, operational columns, badges/decorations, sums/progress and
row actions only where useful. Evidence is not destructively editable.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI
ACL/rules/backend actions are authoritative. Trip cannot bypass Assignment,
Tracker, Meter, Fuel or Tickler owners. Tickler creation requires Tickler User in
addition to Trip authority. Event evidence is immutable.

## HARD GATE 11 — DATABASE IDENTIFIER & ORM NAMING SAFETY
Legacy `_sql_constraints` is forbidden; use `models.Constraint`. PostgreSQL
identifiers must remain <=63 bytes. Many2many relation/column names are explicit
when needed. Unsafe ORM multiple-base classes fail. Duplicate model/XML
ownership fails. Inline One2many/Many2many child fields are validated against
the child comodel. Odoo 19 search groups may not use legacy `string`, `name` or
`expand` presentation attributes.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY
Explicit names, shallow helpers, clear validation messages and stable XML IDs.
Protected state changes happen through named actions/wizards.

## HARD GATE 13 — COMMENTS YANG BERGUNA
Comments explain ownership/security/integration decisions, not obvious syntax.

## HARD GATE 14 — CODEX RETRY LIMIT
A proven runtime failure permits at most two bounded correction cycles per
failure class. Each cycle consumes exact evidence, fixes the root-cause family,
runs the same gates and stops if unresolved. No nested Codex or infinite retry.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX
Source/static PASS is explicitly separated from Windows Odoo install/upgrade,
permission/workflow/cron/report runtime acceptance.




