# FleetOne Component — Direct Full Corrected Build + Runtime Repair Report

## Identity

- Project: FleetOne
- Addon: `fleetone_component`
- Development position: #6
- Target: Odoo 19 Community
- Baseline: original active FleetOne source, excluding every basename starting with `0`
- Functional blueprint: FleetWise Documentation Version 6
- Predecessors: `fleetone_base`, `fleetone_security`, `fleetone_vendor`, `fleetone_cost`, `fleetone_vehicle`
- Architecture: standalone FleetOne; Core247 dependency forbidden
- Implementation mode: Direct Full Addon Build
- Codex executed by ChatGPT for this build: **NO**

## Objective source evidence

- Original active files inventoried: 47
- Original model identities/extensions: 13
- Corrected model identities/extensions/transients: 18
- Missing original model identities: 0
- Missing original fields: 0
- Missing original methods: 0
- Original unique XML IDs preserved: all
- Original ACL IDs preserved: all 36
- Vehicle ownership handoff models recovered here: 2
- Original legacy `_sql_constraints` declarations: 8
- Legacy `_sql_constraints` remaining: 0
- Odoo 19 `models.Constraint` declarations in corrected source: 14
- Meaningful Odoo test methods prepared: 28

## Important corrections

- Registry lifecycle is action-controlled and backend protected.
- Lifecycle events and component readings are immutable evidence.
- Replacement is one transactional business operation over old/new Registries.
- Component Code/Template becomes immutable after lifecycle begins.
- Primary Engine/Transmission/Battery on Unit are derived, not manually maintained.
- Meter Unit relation is a reading-time snapshot rather than a current-Registry related value.
- Duplicate security group/rule architecture is consolidated while preserving old XML IDs as compatibility contracts.
- Dogfooding/sample business data is no longer loaded by the manifest.
- Cron XML contains only small model calls.
- Speculative references to later FleetOne addon models are removed.
- Stock/Maintenance integrations are configurable and require Component Installer backend authority.

## Runtime truth

No Odoo Windows process, database install, upgrade, module test run, or production smoke was executed by ChatGPT when this package was assembled. Source/static PASS therefore means **ready for Windows install testing**, not runtime completion.

## Canonical status

PROJECT_IDENTITY_PREFLIGHT: PASS
HARD_GATE_0: PASS
HARD_GATE_1: PASS
HARD_GATE_2: PASS
HARD_GATE_3: PASS
HARD_GATE_4: PASS
HARD_GATE_5: PASS
HARD_GATE_6: PASS
HARD_GATE_7: PASS
HARD_GATE_8: PASS
HARD_GATE_9: PASS
HARD_GATE_10: PASS
HARD_GATE_12: PASS
HARD_GATE_13: PASS
HARD_GATE_14: PASS
HARD_GATE_15: PASS
ORIGINAL_ACTIVE_FEATURE_LOSS: NONE
CORE247_DEPENDENCY: FORBIDDEN
CODEX_EXECUTED: NO
RUNTIME_EXECUTED: NO
WINDOWS_ODOO_INSTALL_VALIDATED: NO
SOURCE_STATIC_VALIDATION: PASS
SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES

## Runtime repair — 2026-08-14

- Runtime evidence received from the user's Windows Odoo 19 instance: `fleetone.component.registry.search` was rejected while parsing `component_registry_views.xml`.
- Proven root cause: legacy attributes remained on `<group>` elements inside search views.
- Bounded repair applied across all Component search views, not only the first failing line, to avoid a one-error-at-a-time repair loop.
- `expand`, `string`, and `name="groupby"` were removed only from search-view group containers; contained filters/group-by contexts remain intact.
- Source validator now has a dedicated `ODOO19_SEARCH_VIEW_GATE`.
- Codex was not executed.
- Runtime after this repair: **PENDING USER RETEST**.




