# FleetOne Tracker — Direct Full Addon Build Report

## Outcome

A full corrected source package for `fleetone_tracker` #11 was built directly for standalone
FleetOne Odoo 19 Community. Codex was not used.

The build preserves the active Tracker core, corrects the incomplete scaffold packaging,
reclaims tracker-device ownership handed off by `fleetone_vehicle`, completes FleetWise-style
Transfer Unit and should-have-earned UX, separates Tool Tracker into its named future owners,
and adds backend security that does not trust client context flags.

## Architectural decisions

- canonical Unit = `fleet.vehicle`;
- Tracker Master is derived one-to-one from FleetOne-managed Units and cannot be created manually;
- current location changes only through Transfer Unit;
- Tracker History is operational evidence; direct creation is prohibited;
- device lifecycle/assignment writes are controlled and device events are immutable;
- meter values in Tracker are evidence snapshots only;
- Tool Tracker is not implemented in addon #11;
- no Core247 dependency or integration exists.

## Odoo 19 adaptation

The legacy device IMEI and serial uniqueness declarations handed off by Vehicle are represented
by Odoo 19 `models.Constraint`. Production source contains zero legacy `_sql_constraints`.
All final business lists use `<list>`, and search-view group containers contain no legacy group attributes.

## Security

Five Tracker roles, explicit ACLs, allowed-company record rules and backend guards are included.
Protected internal transitions require a private server-side helper plus a superuser environment;
a client-provided context flag alone is insufficient. Narrow elevations preserve initiating user
identity in evidence fields.

## Tests and source evidence

48 Odoo source test methods are prepared across Tracker Master, transfer/billing, GPS device
lifecycle and security/anti-bypass contracts. They have not been executed in Windows Odoo by
this source-build process.

## Runtime truth

No Windows Odoo server, database install, module upgrade or Odoo test runner was executed here.
Runtime acceptance remains pending until the user installs/upgrades the package.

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
CODEX_EXECUTED: NO
RUNTIME_EXECUTED: NO
WINDOWS_ODOO_INSTALL_VALIDATED: NO
ODOO_TESTS_EXECUTED: NO
SOURCE_READY_FOR_RUNTIME: YES

