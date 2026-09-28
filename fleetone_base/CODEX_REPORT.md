# FleetOne Base — Source Completion Report

## Identity

- Project: FleetOne
- Addon: `fleetone_base`
- Target: Odoo 19 Community
- Baseline: original active FleetOne source, excluding every basename starting with `0`
- Functional blueprint: FleetWise Documentation Version 6
- Architecture: standalone FleetOne; Core247 dependency forbidden/not applicable
- Implementation mode for this artifact: direct full corrected addon build; Codex was not executed by ChatGPT

## Objective evidence

- Original active files inventoried: 63
- Original model identities/extensions: 26
- Corrected model identities/extensions: 28
- Missing original model identities: 0
- Missing original fields: 0
- Missing original methods: 0
- Parsed original XML IDs: 176; missing in corrected source: 0
- Original ACL CSV IDs: 10; missing in corrected source: 0
- Known malformed original XML sources repaired rather than dropped: 2
- New justified models: fleetone.highway.tax.monthly.rate, fleetone.master.merge.wizard

## Scope statement

All fifteen user-defined hard gates are satisfied for the **source/static stage**. Runtime remains deliberately separate. No statement in this report means the package has already passed fresh install, upgrade, post-install tests, or production acceptance on Windows Odoo.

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
LEGACY_SQL_CONSTRAINTS_REMAINING: 0
CORE247_DEPENDENCY: FORBIDDEN
CORE247_INTEGRATION: NOT_APPLICABLE
CODEX_EXECUTED: NO
RUNTIME_EXECUTED: NO
WINDOWS_ODOO_INSTALL_VALIDATED: NO
SOURCE_STATIC_VALIDATION: PASS
SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES


## Navigation Contract Correction — 2026-09-18

The prior runtime package incorrectly modeled `FleetOne` as a single top-level application with nine child domain menus. This package corrects that architecture. The nine domain menus are now themselves top-level Home Menu applications. The old `menu_fleetone_root` XMLID is retained only for backward compatibility and is deterministically deactivated. Existing installed addon menu records are reconciled by `fleetone_base` using module ownership, avoiding a requirement to upgrade every addon solely for menu visibility.
