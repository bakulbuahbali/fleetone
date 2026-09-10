# FleetOne Integration — Direct Full Corrected Build Report

## Identity

- Project: FleetOne standalone
- Addon: `fleetone_integration` (#38)
- Target: Odoo 19 Community
- Version: `19.0.2.0.1`
- Authoritative baseline: `fleetone(20260826-111106).md`, excluding every digit-prefixed basename
- Functional blueprint: FleetWise Documentation Version 6
- Direct Full Addon Build: **YES**
- Codex executed by ChatGPT for this build: **NO**

## Architecture / ownership result

Integration #38 is the transport, API/webhook, telemetry and outbound synchronization owner.
It consumes completed FleetOne predecessors #1–#37 without redefining their business
lifecycles. Tracker Unit and Tracker Rate external bridge contracts from the active baseline
are preserved. Meter ingress uses the Meter-owned public service; Fuel pump/API transport
creates only a Fuel-owned Draft Pump Interface Ticket after managed Pump/Tank resolution.
GPS telemetry is retained as Integration evidence and does not fabricate Tracker transfers.

The final engine uses fixed inbound/outbound adapters, governed Provider/Channel/Mapping,
idempotent Event Queue, immutable Attempt/Telemetry/Sync evidence, API Key/HMAC security,
rate/payload limits, credential redaction, exact-host HTTPS with redirect rejection, Run-As
User owner security, retry/dead-letter controls, professional Odoo 19 UI and evidence reports.
There is no arbitrary `safe_eval`, textual-domain engine, later-addon dependency or Core247
coupling.

## Runtime repair 2026-08-26 — Search View searchability

The Odoo 19 activation traceback proved one Integration-owned view defect: the Channel
`Failed Events` filter searched computed non-stored `failed_event_count`. The repaired view
uses the equivalent relational Event-state domain (`failed` / `dead_letter`) and leaves the
live count field non-stored. A new static searchability gate and negative mutation test make
this failure family deterministic before the next runtime attempt. No predecessor addon,
security rule, transport adapter, owner API, or evidence lifecycle was changed.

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

Final source evidence records **93 packaged source files**, including **47 Python**, **23 XML**
and **1 CSV** file; **10 owned persistent models**, **4 transients**, **10 predecessor/standard
extensions**, **44 fixed outbound adapters**, **6 fixed inbound adapters**, **107 XML IDs**, and
**72 prepared Odoo test methods**. Deterministic predecessor validation passes **137 assertions**
and negative guardrail validation passes **29 mutation/failure classes**.

ORIGINAL_ACTIVE_FEATURE_LOSS: NONE
TRACKER_UNIT_EXTERNAL_BRIDGE_PRESERVED: YES (10/10 keys)
TRACKER_RATE_EXTERNAL_FIELDS_PRESERVED: YES (5/5)
TRACKER_RATE_ADDITIVE_PAYLOAD_KEYS_PRESERVED: YES (3/3)
HISTORICAL_ACL_XMLID_PRESERVED: YES
LEGACY_SQL_CONSTRAINTS_REMAINING: 0
LATER_ADDON_DEPENDENCIES: 0
CORE247_DEPENDENCY: 0
CODEX_EXECUTED: NO
ODOO_TESTS_EXECUTED: NO
WINDOWS_ODOO_INSTALL_VALIDATED: NO
WINDOWS_ODOO_UPGRADE_VALIDATED: NO
SOURCE_READY_FOR_ODOO_RUNTIME_TEST: YES
MOVE_READY: NOT_YET_CLAIMED
