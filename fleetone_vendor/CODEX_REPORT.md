
# FleetOne Vendor — Source Completion Report

## Identity

- Project: FleetOne
- Addon: `fleetone_vendor`
- Development order: #3
- Target: Odoo 19 Community
- Authoritative baseline: original active FleetOne Vendor source
- Backup rule: exclude every basename starting with character `0`
- Functional blueprint: FleetWise Documentation Version 6
- Predecessors: `fleetone_base`, `fleetone_security`
- Architecture: standalone FleetOne
- Core247: forbidden / not applicable
- Implementation mode: direct full corrected addon build
- Codex execution by ChatGPT: none

## Objective source evidence

Original active baseline:
- 45 active files
- 12 model identities
- 242 declared fields
- 100 declared methods
- 96 parsable XML IDs
- 9 ACL IDs

Corrected package before ZIP packaging:
- 69 files
- 14 model identities (12 original + 2 ZIP-locator transient models)
- 271 declared fields
- 146 declared methods
- 110 XML IDs
- 37 ACL IDs
- 20 prepared Odoo transaction-test methods
- missing original model identities: 0
- missing original fields: 0
- missing original methods: 0
- missing original XML IDs: 0
- missing original ACL IDs: 0
- legacy `_sql_constraints` declarations: 0

## Major corrections

- Converted all legacy SQL constraints to Odoo 19 `models.Constraint`.
- Adapted Vendor name lookup to Odoo 19 `_search_display_name` while retaining the original `_name_search` compatibility method.
- Preserved Vendor/Price Level/Terms/Vendor Tax/Contract/ZIP/Rating/History and integration contracts.
- Consolidated duplicate ZIP Coverage model declaration without structural loss.
- Attached the original integration mixin to Vendor and protected public write helpers.
- Added company-coherence validation and role-based ACL/record-rule security.
- Corrected Vendor Tax onchange against Base `fleetone.tax.code.tax_rate`.
- Corrected Net terms seed semantics and synchronized original Price Level markup aliases.
- Implemented the four original cron method contracts.
- Repaired the empty original wizard XML as a real FleetWise-style ZIP/postal Vendor locator.
- Added professional statusbars, smart buttons, body actions and One2many row actions only where supported by real business operations.
- Completed Search views and enterprise lists for all independently browsed persistent Vendor models.
- Added Odoo accounting bridges without creating a parallel posting engine or later-FleetOne dependency.

## Runtime boundary

This report is a **source/static completion report**.  It does not state that
Windows Odoo has installed, upgraded, rendered, or executed the addon.  Runtime
acceptance is a separate stage.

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

## Bounded Windows runtime correction — 2026-08-14

Observed error:
`Invalid view fleetone.vendor.search definition in fleetone_vendor/views/vendor_views.xml`.

RUNTIME_DEFECT_CLASSIFICATION: ODOO19_VIEW_SCHEMA_ADAPTATION
SEARCH_VIEW_GROUP_FILES_CORRECTED: 8
ODOO19_SEARCH_GROUP_SCHEMA_GATE: PASS
BUSINESS_FEATURE_REMOVED_BY_FIX1: NONE
CODEX_EXECUTED_FOR_FIX1: NO
WINDOWS_ODOO_RETEST_AFTER_FIX1: PENDING


