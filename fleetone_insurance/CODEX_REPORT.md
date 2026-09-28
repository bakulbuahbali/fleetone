# FleetOne Insurance — Direct Full Corrected Build Report

## Identity

- Project: FleetOne standalone
- Addon: `fleetone_insurance` (#33)
- Target: Odoo 19 Community
- Version: `19.0.2.0.0`
- Authoritative baseline: `fleetone(20260824-051508).md`
- Authoritative source SHA-256: `38e0c74a9ac9583341ac08d213e2035722aa544938b8f743bebba17de5b894ce`
- Functional blueprint: FleetWise Documentation Version 6
- Backup exclusion: every basename beginning with a digit
- Direct Full Addon Build: YES
- Codex executed by ChatGPT for this build: NO

## Architecture / ownership result

`fleetone_insurance` is the canonical FleetOne owner of vehicle Insurance Policy,
Coverage, time-bounded Unit Coverage, Premium schedule evidence, Endorsement and
Claim lifecycle. It does not create a second Unit, Driver, Partner, Document,
Tracker, Repair, Assignment, Trip, Purchase, Contract, or accounting engine.

Vehicle #5 remains owner of the lightweight insurer / insured value / insurance
expiry summary fields; #33 synchronizes those fields from the current Primary
Policy instead of replacing the Vehicle master. Documents #10 remains document
and attachment authority. Purchase #18 remains procurement authority. Repair #22,
Assignment #26, Trip #27, Contract #32 and Tracker #11 are referenced as stable
provenance / navigation owners only.

The active Tracker Insurance bridge `_prepare_insurance_bridge_payload()` is
preserved with its exact six published payload keys: `tracker_unit_id`,
`vehicle_id`, `company_id`, `status`, `current_location_id`, and
`current_partner_id`. The historical ACL XML ID
`access_fleetone_insurance_fleetone_insurance` is also retained.

## Enterprise implementation

- Policy protected lifecycle: Draft → Active ↔ Suspended → Expired / Closed / Cancelled.
- Coverage master and policy-specific limits, deductibles, effective dates and terms.
- Time-bounded Unit coverage with controlled Primary Policy designation and overlap checks.
- Premium/installment schedules and operational payment evidence without accounting posting.
- Controlled Endorsement approval/apply for Unit/Coverage/value/end-date changes.
- Renewal chains, notice windows, expiry activities and daily review cron.
- Claim lifecycle: Draft → Submitted → Survey → Approved / Rejected → Paid → Closed.
- Claim cost lines, deductible/recovery/outstanding calculations and settlement evidence.
- Driver, Repair, Assignment, Trip, Tracker, Contract and location provenance.
- Immutable Policy/Claim audit-event evidence created only by protected backend workflows.
- Vehicle, Partner, Tracker, Document, Purchase, Repair and Contract navigation/extensions.
- Dedicated Search/List/Form on all nine persistent Insurance models; advanced Kanban,
  Calendar, Pivot and Graph views where operationally justified.
- Real statusbars, header workflow actions, smart buttons, form-body actions and
  One2many row actions backed by model methods.
- QWeb Policy Schedule and Claim File reports.
- Viewer/User/Claims Adjuster/Auditor/Manager/Administrator roles, company rules,
  ACLs and backend authorization guards.
- Odoo 19 `models.Constraint`, PostgreSQL identifier safety, Odoo 19 view grammar,
  deterministic static/predecessor/negative guardrails and prepared runtime tests.

## Hard Gate source status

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
HARD_GATE_11: PASS
HARD_GATE_12: PASS
HARD_GATE_13: PASS
HARD_GATE_14: PASS
HARD_GATE_15: PASS

OWNED_PERSISTENT_MODELS: 9
OWNED_TRANSIENT_MODELS: 3
TRACKER_INSURANCE_BRIDGE_PAYLOAD_KEYS_PRESERVED: 6/6
HISTORICAL_INSURANCE_ACL_ID_PRESERVED: YES
TEST_METHOD_COUNT: 52
NEGATIVE_GUARDRAIL_FAILURE_CLASSES: 12
LEGACY_SQL_CONSTRAINTS_REMAINING: 0
BACKUP_BASENAME_FILES: 0
LATER_ADDON_DEPENDENCIES: 0
CORE247_DEPENDENCY: 0
CODEX_EXECUTED: NO
ODOO_RUNTIME_TESTS_EXECUTED: NO
WINDOWS_ODOO_INSTALL_VALIDATED: NO
WINDOWS_ODOO_UPGRADE_VALIDATED: NO
SOURCE_READY_FOR_ODOO_RUNTIME_TEST: YES
MOVE_READY: NOT_YET_CLAIMED

## Runtime boundary

Source/static evidence is not a Windows Odoo runtime claim. A clean install,
upgrade/idempotency run, security/role smoke, workflow smoke, cron execution,
QWeb render and the prepared post-install tests still have to be executed in the
user's actual Odoo 19 environment before `MOVE_READY` can be claimed.

