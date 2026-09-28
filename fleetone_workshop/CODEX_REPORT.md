# FleetOne Workshop — Direct Full Addon Build Report

## Identity

- Project: FleetOne standalone
- Addon: `fleetone_workshop` (#23)
- Target: Odoo 19 Community
- Functional blueprint: FleetWise Documentation Version 6
- Baseline: latest attached FleetOne export; digit-prefixed basenames excluded
- Implementation mode: Direct Full Addon Build
- Codex executed: **NO**

## Architecture result

Workshop is not a second Repair Order engine. `fleetone_repair` #22 owns RO/jobs/labor/parts and closure evidence. Workshop owns internal capacity/planning/execution/QA and hands approved evidence into Repair through ordinary protected owner APIs/models. Physical stock stays Repair + Odoo Stock.

The original active Workshop implementation was tutorial scaffold. Its non-backup folder-structure document contained meaningful enterprise intent, which has been reconciled into owner-safe models and UI rather than copied into duplicate Repair/Stock/Accounting engines.

The deferred Vehicle-era `maintenance.equipment` / `maintenance.request` FleetOne contract is now implemented with the original field/method names preserved.

## Runtime truth

Static/source validation is deterministic and package-local. It does not execute the user's Windows Odoo registry/database. Therefore:

- `SOURCE_STATIC_VALIDATION`: see generated validation report
- `CODEX_EXECUTED: NO`
- `WINDOWS_ODOO_INSTALL_VALIDATED: NO`
- `ODOO_TESTS_EXECUTED: NO`
- `SOURCE_READY_FOR_WINDOWS_INSTALL_TEST`: only YES if final package validation passes

## Final source/static gate

The corrected source is required to pass the package-local deterministic validator after all hardening changes. Canonical source-stage evidence for this build:

- `SOURCE_STATIC_VALIDATION: PASS`
- `ORIGINAL_ACTIVE_WORKSHOP_FILES_ACCOUNTED: PASS (12/12)`
- `ORIGINAL_ACTIVE_FEATURE_LOSS: NONE`
- `LEGACY_SQL_CONSTRAINTS_REMAINING: 0`
- `REPAIR_CANONICAL_OWNER_GATE: PASS`
- `INVENTORY_MASTER_COST_AUTHORITY_GATE: PASS`
- `HISTORICAL_ACL_ID_PRESERVATION_GATE: PASS`
- `WORKSHOP_BAY_CAPACITY_GATE: PASS`
- `CODEX_EXECUTED: NO`
- `WINDOWS_ODOO_INSTALL_VALIDATED: NO`
- `ODOO_TESTS_EXECUTED: NO`
- `SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES`

Source/static PASS is not a runtime, upgrade, browser-render, frozen, or production-readiness claim.

## Runtime Repair Cycle 1 — 2026-08-20

Proven Windows failure: module installation reached `data/workshop_qa_data.xml`
and failed in `fleetone.workshop.qa.item.create()` because
`require_workshop_manager()` used a raw `env.user.has_group()` check. The Odoo
technical superuser used for module loading is privileged but is not required
to be an explicit member of every custom business group.

Repair decision: **KEEP security, fix technical-superuser semantics**. The
shared Workshop role helper now returns true only when `env.su` is true or the
user explicitly holds the requested Workshop group. This fixes trusted module
seed loading without introducing an RPC/context bypass.

- `RUNTIME_REPAIR_CYCLE: 1/3`
- `CODEX_EXECUTED: NO`
- `WINDOWS_FAILURE_19.0.2.0.0: CONFIRMED`
- `WINDOWS_RETRY_19.0.2.0.1: PENDING USER TEST`
- `MODULE_DATA_SEED_SECURITY_GATE: PASS` after static validation


## Runtime Repair Cycle 2 — 2026-08-20

Proven Windows failure after replacing Cycle-1 source: Odoo progressed past
`data/workshop_qa_data.xml` and failed while validating
`fleetone.workshop.order.search`. The `Overdue` filter used
`[("overdue", "=", True)]`, but `overdue` was a non-stored computed Boolean with no
`search=` method. Odoo therefore could not translate the domain to SQL.

Repair decision: **KEEP live overdue semantics; add explicit search translation**.
Storing the flag would be incorrect because time can make an order overdue without any
write that would trigger recomputation. `_search_overdue()` now derives the filter from
`promised_date` and lifecycle `state`. The list view also loads `overdue` explicitly for
its existing danger decoration.

- `RUNTIME_REPAIR_CYCLE: 2/3`
- `CODEX_EXECUTED: NO`
- `WINDOWS_FAILURE_19.0.2.0.1: CONFIRMED`
- `WINDOWS_RETRY_19.0.2.0.2: PENDING USER TEST`
- `ODOO19_COMPUTED_SEARCHABILITY_GATE: PASS` after static validation
- `WORKSHOP_OVERDUE_DECORATION_FIELD_GATE: PASS` after static validation

