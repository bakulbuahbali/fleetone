# FleetOne Integration — Enterprise Development Guardrail

This document is a hard gate. A syntax/test PASS cannot override preservation, ownership,
security, UX, database-safety, transport-safety or runtime failures.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0
PROJECT=FleetOne standalone; ADDON=`fleetone_integration`; ORDER=#38; TARGET=Odoo 19 CE;
BLUEPRINT=FleetWise Documentation Version 6; BASELINE=latest supplied FleetOne composite;
BACKUPS=every digit-prefixed basename excluded; PREDECESSORS=#1–#37; #39/#40 dependency
forbidden; Core247 dependency forbidden; runtime claims must be proven separately.

## HARD GATE 1 — CODEX BUKAN ARCHITECT
Codex is a bounded implementation worker only. Architecture, ownership, fixed adapters,
security, dependencies and acceptance criteria are decided before Codex work. Codex may
not redesign, delete valid capability, weaken guards or retry indefinitely.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION
Preserve exactly `fleetone.tracker.unit._prepare_external_integration_payload()` and all
10 original keys. Preserve Tracker Rate fields `external_sync_enabled`, `external_source`,
`external_reference`, `last_external_sync_at`, `integration_note`; preserve
`_prepare_external_rate_payload()` composition over predecessor
`_prepare_rate_export_payload()`. Preserve historical ACL XML ID
`access_fleetone_integration_fleetone_integration`.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS
Completeness requires authenticated ingress, idempotency, retry/dead-letter, evidence,
owner-safe Meter/Fuel operations, telemetry, EDI metadata, fixed outbound adapters,
transport hardening, scheduler, multi-company security, human workflows, professional UI,
reports, settings with real consumers and separate runtime acceptance.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY
The structural inventory records original active source, ten final persistent owner models,
four transients, predecessor extensions, controllers/services/security/data/views/reports,
and KEEP/KEEP_AND_HARDEN/REUSE_OWNER/DEFER/REJECT decisions.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE
Responsibilities are separated into Provider, Channel, Mapping, Event, Attempt, Device,
Telemetry Message, Sync Profile/Run, owner extensions, services, controllers and wizards.
No giant generic integration class and no opaque executable mapping DSL.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN
Operational forms follow the user's work: configure → validate/activate → monitor → process
→ inspect evidence → retry/dead-letter. Statusbars and buttons call real backend methods.

## HARD GATE 7 — UI/UX MATRIX PER MODEL
Every persistent owner model has explicit Search/List/Form. Event, Telemetry and Sync Run
add analytical views where useful. One2many rows expose purposeful navigation/actions.

## HARD GATE 8 — SEARCH VIEW WAJIB
All ten persistent models must have dedicated Odoo 19 Search views with operational fields,
filters and plain `<group>` containers. Search/filter domains may only reference searchable
fields: computed non-stored fields without an explicit `search=` method are forbidden in
Search View domains. Derived attention filters must use equivalent stored/relational owner
fields instead of denormalizing live counts merely to satisfy view compilation.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY
Use Odoo 19 `<list>`, useful identifiers, company/provider/state/direction/time/error context,
badges/decorations, optional columns and safe row actions. Immutable evidence lists disable
create/edit/delete.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI
ACLs, record rules and backend methods are authoritative. Credential fields are restricted;
inbound authenticates before evidence creation; source operations run as a normal Channel
Run As User; source drill-down never sudo; evidence creation/update uses a private object
token; GPS does not overwrite Tracker evidence; Meter/Fuel owner APIs remain authoritative.

## HARD GATE 11 — DATABASE IDENTIFIER & ORM NAMING SAFETY
Legacy `_sql_constraints` is forbidden; use `models.Constraint`. Explicit M2M relation
identifiers must be <=63 bytes. Duplicate XML IDs, unsafe multiple ORM/Python inheritance,
Odoo 19 `<tree>`, invalid Search `<group>` attributes, unknown One2many child fields and
predecessor model redefinition fail closed.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY
Use named adapters, straightforward ORM, small helpers, direct domains, stable XML IDs and
fixed transformations. Arbitrary model/domain/code, `safe_eval`, `eval`, `exec` and dynamic
imports are forbidden.

## HARD GATE 13 — COMMENTS YANG BERGUNA
Comments explain security elevation, owner boundaries, exact predecessor contracts,
idempotency, retry behavior and transport controls. They do not narrate obvious syntax.

## HARD GATE 14 — CODEX RETRY LIMIT
Each later proven runtime root-cause family gets at most **two bounded correction cycles**.
Use the exact earliest traceback; fix only the proven Integration-owned root cause; preserve
all previous gates; rerun deterministic validators; after cycle two stop with explicit
blockers. Nested Codex and endless retry are forbidden.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX
The completeness matrix separates source/static PASS from fresh install, upgrade, web
controller, real HTTP/HMAC, scheduler, role matrix, QWeb and end-to-end business acceptance.
`SOURCE_STATIC_VALIDATION: PASS` is never a runtime claim.
