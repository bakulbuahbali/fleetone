
# FleetOne Mobile — Enterprise Development Guardrail

This document is a hard gate. Syntax or test PASS cannot override preservation,
ownership, security, UI/UX, database-safety, dependency-direction or runtime gates.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

PROJECT=FleetOne standalone; ADDON=`fleetone_mobile`; ORDER=#39; TARGET=Odoo 19 Community;
BLUEPRINT=FleetWise Documentation Version 6; AUTHORITATIVE_SOURCE=`fleetone(20260827-215831).md`;
BACKUPS=every digit-prefixed basename excluded; PREDECESSORS=#1–#38; LATER=#40 forbidden;
CORE247=forbidden; RUNTIME_STATUS=proved separately.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Codex is a bounded implementation worker only. It may implement a fixed contract but may
not redesign ownership, replace predecessor lifecycles, simplify security, add arbitrary
RPC, introduce #40 dependency, or retry indefinitely.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Preserve the active `fleetone.tracker.unit._prepare_mobile_bridge_payload()` method and
all eight keys exactly: `tracker_unit_id`, `vehicle_id`, `vehicle_name`,
`vehicle_license_plate`, `status`, `current_location_name`, `current_location_type`,
`current_duration_hours`. Preserve historical ACL XML ID
`access_fleetone_mobile_fleetone_mobile`. Tutorial scaffold is not business functionality.
Digit-prefixed backup files are excluded by contract.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Completeness requires trusted-device lifecycle, revocable sessions, offline idempotency,
bounded retries/dead-letter, role-safe owner calls, Mobile Inbox, media/GPS evidence,
settings, cron, multi-company rules, professional UI, source navigation, documented
runtime acceptance and no raw-token persistence. Test count is supporting evidence only.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

`FLEETONE_MOBILE_FULL_STRUCTURAL_INVENTORY.md` inventories owners, extensions, controllers,
wizards, security, UI, assets, tests and explicit KEEP/REUSE/REJECT decisions.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

One responsibility per file: Device, Session, Sync, Inbox, Media, GPS, Tracker bridge,
predecessor navigation and Settings. Controllers normalize HTTP only; business dispatch
lives in a readable fixed owner operation map. No giant metaprogramming framework.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Device and Sync forms follow operator work: lifecycle in header/statusbar, identity and
security evidence, smart navigation, human-readable state, protected evidence and clear
One2many history. Advanced buttons call real backend methods.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

All six persistent Mobile-owned models have dedicated Search/List/Form. Device adds Kanban;
Sync and GPS add Pivot/Graph. Evidence models stay read-only. No decorative feature is
added without an operational purpose.

## HARD GATE 8 — SEARCH VIEW WAJIB

Every persistent model has a dedicated Odoo 19 Search View. Search/filter domains may only
reference searchable fields. A computed non-stored field without explicit `search=` is
forbidden in a Search domain.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

All Lists use Odoo 19 `<list>`, operational identifiers, dates, User/Device context,
state badges/decorations and row actions where useful. Immutable evidence is not inline editable.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

Invisible buttons are not authorization. Pairing, tokens, Sync, Media and GPS are guarded
in backend code. Mobile role never implies Assignment/Trip/Workshop/Meter/Fuel/Alerts roles.
Bearer execution uses the paired real Odoo user so predecessor ACLs/rules/actions remain
authoritative. Raw tokens and pairing codes must never be persistent model fields.

## HARD GATE 11 — DATABASE IDENTIFIER & ORM NAMING SAFETY

Legacy `_sql_constraints` is forbidden; use `models.Constraint`. Explicit relation names
must remain PostgreSQL-safe. Duplicate model ownership, duplicate XML IDs, unsafe ORM/Python
multiple inheritance, Odoo 19 `<tree>`, invalid Search `<group>` attributes and unknown
view fields fail closed.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Use direct ORM, explicit field names, named owner operations, shallow helpers and stable
XML IDs. No `safe_eval`, arbitrary textual domain, client-supplied model/method dispatch,
dynamic import/exec or clever indirection that makes manual maintenance harder.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain security boundaries, owner handoff, token/evidence decisions and Odoo 19
compatibility. They must not narrate obvious syntax.

## HARD GATE 14 — CODEX RETRY LIMIT

A later proven Mobile-owned runtime defect family gets at most TWO bounded correction cycles.
Each consumes the earliest exact traceback, fixes only that family, reruns all deterministic
gates and stops after cycle two if unresolved. Nested Codex is forbidden.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`FLEETONE_MOBILE_ENTERPRISE_COMPLETENESS_MATRIX.md` explicitly separates source/static
completeness from Windows Odoo install, upgrade, API, browser/PWA, scheduler and role-matrix
runtime acceptance. `SOURCE_STATIC_VALIDATION: PASS` never means runtime PASS.

### Odoo 19 resource API hard gate

Controller code must not import or call `odoo.modules.module.get_module_resource`. Odoo 19 addon-resource reads use `odoo.tools.file_open`/`file_path`; reintroducing the removed API is a source-gate failure.

