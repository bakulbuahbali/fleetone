# FleetOne Alerts — Enterprise Development Guardrail

This is a hard gate, not optional guidance. A syntax/test PASS cannot override failed
preservation, ownership, security, UI/UX, database-safety, or runtime gates.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

PROJECT=FleetOne standalone; ADDON=`fleetone_alerts`; ORDER=#35; TARGET=Odoo 19 Community;
BLUEPRINT=FleetWise Documentation Version 6; AUTHORITATIVE_SOURCE=latest supplied active
FleetOne composite; BACKUPS=every digit-prefixed basename excluded; PREDECESSORS=#1–#34;
LATER_DEPENDENCIES=#36+ forbidden; RUNTIME_STATUS=must be proven separately.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Codex is a bounded implementation worker only. Architecture, source ownership,
dependencies, security and acceptance criteria are fixed before Codex may act. Codex
may not redesign the rule engine, delete valid integrations, replace owner models,
simplify security, introduce later dependencies, or retry indefinitely.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Preserve the active Tracker History fields `alerts_bridge_enabled`,
`alert_candidate_state`, `alert_candidate_note`; methods
`_compute_alert_candidate_state`, `_compute_alert_candidate_note`,
`_prepare_alert_bridge_payload`; all 11 payload keys; Tracker Unit method
`_prepare_alerts_bridge_payload` and all 9 payload keys; and historical ACL XML ID
`access_fleetone_alerts_fleetone_alerts`. Compliance #34's published downstream handoff
(Task attention, critical Findings, Incidents and formal Certificate expiry) is also a
no-loss predecessor contract. Tutorial-only commented scaffold is rejected with documented
reason, not mistaken for business functionality.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Completeness requires real rule execution, owner-safe adapters, dedupe, cooldown,
subscriptions, delivery evidence, acknowledgement/resolution, auto-resolution, digest,
cron, security, multi-company boundaries, complete Compliance Certificate-expiry coverage,
professional UX, reports, settings consumers, maintainable code and separate runtime
acceptance. Test quantity is supporting evidence,
not the definition of enterprise completeness.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

`FLEETONE_ALERTS_FULL_STRUCTURAL_INVENTORY.md` inventories active baseline, final owners,
extensions, transients, data/UI/security/report assets and explicit KEEP/REUSE/DEFER/
REJECT decisions.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

One responsibility per focused file: Rule, Event, Channel, Subscription, Delivery,
Execution, Digest, source bridges, settings and four wizards. Explicit helpers are
preferred over metaprogramming. No giant generic alert framework and no opaque dynamic
configuration language.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Alert Event form follows operator work: urgency/status, source context, ownership,
message/evidence, occurrence/delivery evidence, acknowledgement and resolution. Workflow
buttons and statusbar call real backend methods. Rule form separates source condition,
timing/throttling, delivery/subscription and execution evidence.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every owned persistent model has explicit Search/List/Form coverage. Alert Event adds
Kanban/Calendar/Pivot/Graph. Execution adds Pivot/Graph. Evidence models stay read-only.
No fabricated Gantt/map/dashboard is added just to look advanced.

## HARD GATE 8 — SEARCH VIEW WAJIB

All seven independently browsed persistent models have dedicated Odoo 19 search views
with operational fields, filters and plain `<group>` group-by containers.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Lists use Odoo 19 `<list>`, meaningful identifiers, state/severity badges, dates,
ownership and optional evidence columns. Immutable evidence lists disable destructive
editing.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

Invisible buttons are not authorization. ACLs, company rules and backend methods are
authoritative. Event source/lifecycle evidence cannot be forged by RPC/import. Manual
source runs are fixed-adapter and same-company only; Rule recipients/channels and Event,
Delivery, Execution and Digest relationships are backend company-validated. Disabling the
preserved Tracker alert bridge requires Alerts Manager authority. Source drill-down remains
normal-user access, so Alerts never grants cross-domain source rights.

## HARD GATE 11 — DATABASE IDENTIFIER & ORM NAMING SAFETY

Legacy `_sql_constraints` is forbidden; use `models.Constraint`. Explicit Many2many
relation identifiers must stay within PostgreSQL's 63-byte limit. Shared-scope uniqueness
is reinforced in Python where NULL would weaken SQL uniqueness. Unsafe multiple ORM/Python
bases, duplicate model ownership, duplicate XML IDs, Odoo 19 `<tree>`, invalid Search
`<group>` attributes and unknown inline child fields fail closed.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Use direct ORM code, named source adapters, readable domains, shallow helpers and stable
XML IDs. Avoid `safe_eval`, arbitrary textual domains, dynamic imports/execution and
clever generic frameworks that make manual maintenance harder.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain owner boundaries, security elevation, predecessor compatibility,
deduplication/throttling and non-obvious Odoo decisions. They do not restate syntax.

## HARD GATE 14 — CODEX RETRY LIMIT

Any later proven runtime defect family gets at most **two bounded correction cycles**.
Each cycle consumes exact runtime evidence, fixes the earliest Alerts-owned root cause,
preserves previous gates, reruns deterministic validation, and stops after cycle two if
still failing. Nested Codex and endless retry loops are forbidden.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`FLEETONE_ALERTS_ENTERPRISE_COMPLETENESS_MATRIX.md` explicitly separates source/static
completeness from Windows Odoo fresh-install, upgrade, scheduler, mail/activity, security
and user-workflow acceptance. `SOURCE_STATIC_VALIDATION: PASS` is never a runtime claim.

