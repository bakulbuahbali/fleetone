



# FleetOne Vehicle — Direct Full Addon Build Report

## Identity

- Project: FleetOne standalone
- Addon: `fleetone_vehicle` (#5)
- Target: Odoo 19 Community
- Implementation baseline: current active original FleetOne export supplied on 14 Aug 2026, excluding every basename beginning with a digit
- Functional blueprint: FleetWise Documentation Version 6
- Predecessors: `fleetone_base`, `fleetone_security`, `fleetone_vendor`, `fleetone_cost`
- Core247 dependency/integration: forbidden / not applicable
- Implementation mode: Direct Full Addon Build
- Codex executed: NO

## Source decisions

The original addon mixed Unit Master with component, meter, PM, license, tickler, tracker, contract, tool, stock and maintenance engines. Copying that source unchanged would violate the published 40-addon ownership order and create future duplicate owners. The corrected package therefore preserves Unit-owned capabilities here and records every moved capability in the Master Model Registry.

`fleet.vehicle` is the sole operational Unit master. The original `fleetone.vehicle.master` identity is reconciled through MERGE_WITHOUT_LOSS. Vehicle Condition and Unit Picture stay owned here. Unit ID renumbering is controlled and audited rather than implemented by raw-key cascade.

## Validation boundary

Deterministic source checks were run by `scripts/validate_manifest.py` and Python compileall. The validator passed with **30 Odoo test methods** discovered, zero legacy SQL-constraint declarations, clean XML/CSV syntax, dependency/ownership gates, and required enterprise UI/evidence contracts. Windows Odoo install/upgrade/runtime tests were not run by ChatGPT and are not claimed.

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
ORIGINAL_ACTIVE_FEATURES_ACCOUNTED_FOR: YES
LEGACY_SQL_CONSTRAINTS_REMAINING: 0
CORE247_DEPENDENCY: FORBIDDEN
CORE247_INTEGRATION: NOT_APPLICABLE
CODEX_EXECUTED: NO
RUNTIME_EXECUTED: NO
WINDOWS_ODOO_INSTALL_VALIDATED: NO
SOURCE_STATIC_VALIDATION: PASS
SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES





