# FleetOne Maintenance Recall — Direct Full Corrected Build Report

## Identity
- Project: FleetOne standalone
- Addon: `fleetone_maintenance_recall`
- Position: supplemental compatibility/workbench addon outside the authoritative numbered 40-addon order
- Target: Odoo 19 Community
- Version: `19.0.2.0.0`
- Functional blueprint: FleetWise Documentation Version 6
- Authoritative technical baseline: `fleetone(20260828-074422).md`
- Source SHA-256: `94a7eddf687fa2555e27267aef1b035f06bc46bb65d14a2fd5e832b1ea13609e`
- Codex role: bounded implementation worker only

## Ownership result
The canonical Recall Campaign/Unit/Event lifecycle remains in `fleetone_recall` #25. This addon does not create a parallel Recall Campaign, Repair Order, Tickler, Workshop Order, Maintenance History, Alert, Integration Event or AI Prediction owner. It owns only immutable `fleetone.maintenance.recall.checkpoint` review evidence and one review wizard, while extending the canonical Campaign with maintenance coordination metadata and smart navigation.

## Frozen source evidence
- Packaged source files: 47
- Owned persistent models: 1
- Owned transient models: 1
- Canonical Recall extensions: 1
- Checkpoint Search/List/Form: 1/1
- Local view fields checked: 95
- Local object buttons checked: 13
- Search-domain expressions checked: 9
- Predecessor/cross-domain assertions: 37
- Negative guardrail classes: 24
- Odoo tests prepared: 10; executed: NO
- Digit-prefixed backup files: 0
- Legacy `_sql_constraints`: 0
- Public HTTP routes: 0
- Core247 dependency: 0
- Official 40-addon order mutation: 0
- Windows install/upgrade validated: NO
- MOVE_READY: NOT_YET_CLAIMED

## Hard Gate result
Hard Gates 0–15 are encoded in `docs/FLEETONE_MAINTENANCE_RECALL_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md`, the inventory/preservation/UI/security/integration/completeness matrices, primary validator, latest-source predecessor validator and 24-class negative mutation suite. Source/static PASS is not a Windows runtime claim.
