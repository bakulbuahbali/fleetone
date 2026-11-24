
# FleetOne Contract — Enterprise Development Guardrail

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

PROJECT=FleetOne standalone; ADDON=`fleetone_contract`; ORDER=#32; TARGET=Odoo
19 CE; BLUEPRINT=FleetWise V6; AUTHORITATIVE_SOURCE=latest active composite;
PREDECESSORS=#1–#31; LATER_DEPENDENCIES=forbidden; digit-prefixed basenames are
backup artifacts and forbidden in the release package.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Architecture, ownership, dependency direction, security and acceptance criteria
are fixed before any Codex work. Codex may only implement a bounded source- or
runtime-proven defect inside those boundaries.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Preserve active Contract Tracker bridge behavior, predecessor Vendor Contract
ownership, published predecessor IDs and all meaningful business intent. No
feature may be deleted merely to satisfy a test.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

Completion requires lifecycle, Unit coverage, FleetWise Contract Code, SLA,
commercial terms, renewal, expiry, immutable evidence, security, professional
UI, reports, owner-safe integrations and runtime acceptance—not only tests.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

Every owned persistent/transient model, predecessor extension, security asset,
view, report, data file, validator and test is inventoried.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Business responsibilities are separated into focused files. No giant hidden
framework, arbitrary dynamic execution or generated metaprogramming.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Main Contract form follows operator flow with header workflow actions, real
statusbar, smart buttons, body actions, logical notebook pages and inline row
actions.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

Every independently browsed persistent model has an explicit Search/List/Form
decision; analysis views are added only when useful.

## HARD GATE 8 — SEARCH VIEW WAJIB

Every independently browsed owned persistent model has a dedicated Odoo 19
Search View with operational filters and plain group-by containers.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Odoo 19 `<list>` views show meaningful identity, status, dates, values and
operational actions; evidence lists are read-only.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

ACLs, record rules and backend methods—not invisible buttons—authorize lifecycle
and evidence. Immutable Contract Events cannot be edited/deleted.

## HARD GATE 11 — DATABASE IDENTIFIER & ORM NAMING SAFETY

Legacy `_sql_constraints` is forbidden. Use `models.Constraint`; keep database
identifiers <=63 bytes; use explicit short M2M relations when needed; reject
unsafe ORM multiple inheritance, duplicate XML IDs, legacy `<tree>` and invalid
Search `<group>` presentation attributes; validate inline relational child
fields against their child comodel.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Use direct ORM, explicit methods, shallow helpers, readable validation and
stable XML IDs. Lifecycle changes occur through named actions.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain ownership, security boundaries, predecessor compatibility and
non-obvious Odoo decisions instead of restating syntax.

## HARD GATE 14 — CODEX RETRY LIMIT

Maximum **two bounded correction cycles per proven failure class**. Each cycle
must consume exact failure evidence, repair only the root-cause family and rerun
the same deterministic gate. Nested Codex/endless retry is forbidden.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

Source completeness and real Windows Odoo runtime acceptance are reported
separately. Static PASS never means install/upgrade/production PASS.

