

# FleetOne Repair — Direct Full Corrected Build Report

## Identity

- PROJECT: FleetOne standalone
- ADDON: `fleetone_repair` (#22)
- TARGET: Odoo 19 Community
- VERSION: `19.0.2.0.0`
- AUTHORITATIVE BASELINE: latest active user-supplied FleetOne source after excluding every basename beginning with digit `0`
- FUNCTIONAL BLUEPRINT: FleetWise Documentation Version 6
- BUILD MODE: Direct Full Addon Build
- CODEX EXECUTED: **NO**
- CORE247 DEPENDENCY: **FORBIDDEN**
- ADDON #23+ DEPENDENCY: **FORBIDDEN**

## Preservation evidence

The original active executable Repair contract is the eight-key
`fleetone.tracker.unit._prepare_repair_bridge_payload()` payload. It is preserved exactly.
The original Repair scaffold/design intent is completed rather than silently reduced: Repair
Order General Information, Repair Codes, Labor/Vendor, Parts, Due PM, Due Tickler,
Close/Reopen, RO Part Transaction, RO Update Logging, Unit/Vendor/Meter/Inventory integration,
reporting and enterprise UI are represented in the final source.

## Final static metrics

- Python AST compile: 29/29 PASS
- XML parse: 22 PASS
- Model/extension identities: 21
- Field declarations: 155
- Method declarations: 153
- Odoo 19 `models.Constraint`: 4
- Legacy `_sql_constraints` remaining: 0
- XML IDs: 70
- ACL rows: 19
- Test methods: 35
- List views: 9
- Search views: 6
- Form views: 10
- Kanban/Pivot/Graph: 1/1/1
- Statusbars: 2
- Smart buttons: 18
- Object buttons: 61

## Enterprise Development Guardrail status

```text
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
ORIGINAL_ACTIVE_FEATURE_LOSS: NONE AT SOURCE-CONTRACT LEVEL
ORIGINAL_TRACKER_REPAIR_BRIDGE: PRESERVED_EXACTLY
LEGACY_SQL_CONSTRAINTS_REMAINING: 0
CORE247_DEPENDENCY: FORBIDDEN
LATER_ADDON_DEPENDENCY_GATE: PASS
CODEX_EXECUTED: NO
SOURCE_STATIC_VALIDATION: PASS
SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES
WINDOWS_ODOO_INSTALL_VALIDATED: NO
ODOO_TESTS_EXECUTED: NO
PRODUCTION_READY: NOT CLAIMED
FROZEN: NOT CLAIMED
```

Hard Gate 11 is intentionally absent because the user's canonical numbering intentionally
skips it. Static/source PASS does not imply Windows runtime PASS.


