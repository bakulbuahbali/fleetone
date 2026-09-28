# FleetOne License & Certification — Direct Full Corrected Build Report

## Identity

- Project: FleetOne standalone
- Addon: `fleetone_license_cert` (#8)
- Target: Odoo 19 Community
- Version: `19.0.2.0.1`
- Authoritative baseline: current active FleetOne export supplied on 14 Aug 2026, excluding every basename beginning with digit `0`
- Functional blueprint: FleetWise Documentation Version 6, Employee License / Certification
- Finished predecessor: `fleetone_driver` (#7), plus earlier completed predecessors #1–#6
- Core247 dependency/integration: forbidden / not applicable
- Build mode: Direct Full Addon Build
- Codex executed by ChatGPT: **NO**

## Ownership and integration result

The original active addon contained 9 model/extension identities. Driver-owned License/Certification capability is retained and hardened. The finished Driver addon explicitly hands `fleetone.driver.license`, `fleetone.driver.medical`, and `fleetone.driver.training` to addon #8; all three handoff contracts are reconciled fail-closed.

The original addon #8 also contained Unit/Vehicle licensing identities. Those are formally assigned to published owner `fleetone_license` (#9): `fleetone.vehicle.license`, `fleetone.permit`, and the `fleet.vehicle` licensing extension. They are not silently deleted and they are not loaded here through a reverse dependency.

A second cross-addon collision was resolved before packaging: old addon #9 defines the shared `fleetone.license.type` master that addon #8 already needs. The complete active #9 License Type contract is therefore reclaimed early into #8: **38 fields, 24 methods and 5 Odoo 19 constraints** are preserved. Addon #9 must reuse/extend this master when rebuilt. Its old `fleetone.employee.license` overlaps employee licensing now owned by #8 and must later be reconciled/migrated rather than run as a parallel engine.

## Enterprise implementation highlights

- real Driver License lifecycle with backend-protected Draft/Active/Suspended/Expired/Cancelled transitions;
- controlled renewal wizard with date/reference/reason capture;
- Driver Certification assessment workflow including Pending/Pass/Fail;
- Driver Medical/Screening evidence including DOT-style physical, drug-screen and fit-for-duty semantics;
- Driver Training history with completion/cancellation and a dependency-free forward Time Tracker contract;
- canonical Driver integration without a second employee/driver master;
- HR Employee and Contact navigation/compliance bridges;
- role-based ACLs, company record rules and backend action authorization;
- module-private non-serializable lifecycle capability token instead of a client-spoofable boolean context flag;
- professional forms, statusbars, smart buttons, body actions, One2many row Open actions, explicit search views and Odoo 19 `<list>` views;
- daily expiry refresh/activity crons and settings;
- complete documentation, model registry, preservation matrix, downstream contracts and runtime boundary.

## Objective source/static evidence

- Original active files: **21**
- Original model identities/extensions: **9**
- Corrected unique model/extension identities: **13**
- Original kept fields missing: **0**
- Original kept methods missing: **0**
- Driver handoff reconciliation: **PASS**
- Addon #9 License Type handoff: **PASS**
- Odoo 19 `models.Constraint` declarations: **8**
- Legacy `_sql_constraints` remaining: **0**
- Loaded XML IDs: **64**
- ACL rows: **18**
- Meaningful prepared Odoo test methods: **38**
- Python compileall: **PASS**
- XML parse: **PASS (17 files)**
- Digit-prefixed production artifact gate: **PASS**

## Hard Gate status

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

Hard Gate 11 is intentionally not invented.

## Canonical source-stage status

ORIGINAL_ACTIVE_FEATURE_LOSS: NONE
LEGACY_SQL_CONSTRAINTS_REMAINING: 0
CORE247_DEPENDENCY: FORBIDDEN
CORE247_INTEGRATION: NOT_APPLICABLE
LATER_FLEETONE_HARD_DEPENDENCY: NONE
CODEX_EXECUTED: NO
RUNTIME_EXECUTED: NO
WINDOWS_ODOO_INSTALL_VALIDATED: NO
WINDOWS_ODOO_UPGRADE_VALIDATED: NO
ODOO_TESTS_EXECUTED: NO
SOURCE_STATIC_VALIDATION: PASS
SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES

## Runtime truth

This report proves source/static readiness only. It does **not** claim that the user's Windows Odoo registry/database has installed, upgraded, rendered or executed this addon. The next acceptance gate is the real Odoo 19 install/upgrade test on the user's environment.

## Runtime repair — computed field searchability — 2026-08-14

- Real Windows Odoo 19 evidence rejected the Driver search view because `license_cert_compliance_status` was computed but unsearchable.
- Added explicit Odoo ORM search methods to `license_cert_compliance_status` and the downstream boolean `license_cert_operationally_compliant`.
- Aggregate compliance remains non-stored to preserve live, time-sensitive semantics.
- Validator now checks computed-field searchability for Driver search domains.
- Added runtime-oriented search tests.
- Codex was not executed.
- Runtime after repair: PENDING USER RETEST.

