
# FleetOne Mobile — Direct Full Corrected Build Report

## Identity

- Project: FleetOne standalone
- Addon: `fleetone_mobile` (#39)
- Target: Odoo 19 Community
- Version: `19.0.2.0.1`
- Functional blueprint: FleetWise Documentation Version 6
- Authoritative technical baseline: `fleetone(20260827-215831).md`
- Authoritative baseline SHA-256: `7f006635d388b318c378da8208ef496d35b025f7716b312905aedb8afd320e2a`
- Direct Full Addon Build: YES
- Codex executed by ChatGPT for this build: **NO**

## Architecture / ownership result

Mobile #39 owns trusted Device, revocable Session, Offline Sync, Mobile Inbox,
Media evidence and GPS/Heartbeat evidence. It consumes predecessor contracts without
moving Assignment, Trip, Workshop, Meter, Fuel, Alert, Tracker, Unit or Driver lifecycle
ownership. The active Tracker Unit `_prepare_mobile_bridge_payload()` contract is
preserved exactly with all eight original keys and the historical Mobile ACL XML ID is
preserved on a real Mobile model.

The field-operation dispatcher is a fixed 13-operation whitelist. It re-enters Odoo as
the paired real `res.users`, so predecessor ACLs, record rules and backend action guards
remain authoritative. There is no arbitrary model/method execution, textual domain,
`safe_eval`, dynamic `getattr`, or Mobile-role privilege shortcut.

The final owner-contract reconciliation uses Trip Inspection values `pretrip/posttrip`,
the owner field `comment`, Meter source `api` plus `MOBILE:<idempotency>` reference, and
maps FleetOne Driver to Fuel's `hr.employee` owner field through `fleetone.driver.employee_id`.
Fuel `pump_import` remains outside Mobile ownership.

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

Final deterministic source evidence records 6 owned persistent models, 2 transients,
8 predecessor extensions, 13 fixed owner-safe Mobile operations, Search/List/Form 6/6,
11 HTTP/PWA routes, 95 XML IDs, 46 prepared Odoo test methods, 73 latest-predecessor
assertions and 35 negative mutation failure classes.

ORIGINAL_ACTIVE_FEATURE_LOSS: NONE
TRACKER_UNIT_MOBILE_PAYLOAD_KEYS_PRESERVED: 8/8
HISTORICAL_ACL_XMLID_PRESERVED: YES
LEGACY_SQL_CONSTRAINTS_REMAINING: 0
DIGIT_PREFIXED_BACKUP_FILES: 0
LATER_ADDON_DEPENDENCIES: 0
CORE247_DEPENDENCY: 0
ARBITRARY_DYNAMIC_MOBILE_DISPATCH: FORBIDDEN/PASS
RAW_TOKEN_PERSISTENCE: FORBIDDEN/PASS
CODEX_EXECUTED: NO
ODOO_TESTS_EXECUTED: NO
WINDOWS_ODOO_INSTALL_VALIDATED: NO
WINDOWS_ODOO_UPGRADE_VALIDATED: NO
SOURCE_READY_FOR_ODOO_RUNTIME_TEST: YES
MOVE_READY: NOT_YET_CLAIMED

## Odoo 19 runtime repair — 2026-08-27

The Windows activation traceback proved that `odoo.modules.module.get_module_resource` is unavailable in Odoo 19.0.20251214. The bounded repair changes only PWA static-resource lookup to the Odoo 19 `odoo.tools.file_open` API. PWA routes, owner contracts, Mobile security, models and predecessor lifecycles are unchanged. Static validation now rejects any reintroduction of `get_module_resource`.

