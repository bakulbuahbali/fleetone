# FleetOne Recall — Latest Source Reconciliation

## Authoritative input

- Latest all-FleetOne source reviewed: `fleetone(20260821-014018).md`.
- SHA256: `12eb33ca69e3b571a600080a4372e1ee8f17406ec2e18153a48ce942c3c17a5a`.
- Functional blueprint: FleetWise Documentation Version 6, Recall Campaign Forms page 71.
- Addon order: `fleetone_recall` is #25, immediately after `fleetone_maintenance_history` #24.
- Every basename beginning with digit `0` is excluded as backup evidence.

## Original Recall baseline

The latest source contains 13 files under `fleetone_recall`, of which one is `00__manifest__.py` and is excluded by the project backup rule. The remaining 12 active files are the original active baseline.

The executable active Recall addon is an Odoo tutorial scaffold: its manifest loads generic `views.xml` / `templates.xml`, model and controller examples are commented placeholders, and the ACL points to a placeholder model. The active `docs/folder_file_structure.md` carries the meaningful Recall product intent: Recall Campaign, Unit lines, mass RO/Tickler creation, Unit/Repair/Tickler bridges, wizards, security, reminder job, reports and tests.

The corrected addon therefore preserves the meaningful business intent and historical ACL XML ID while rejecting non-functional tutorial placeholders as architecture.

## Cross-addon reconciliation

The corrected implementation was checked against the same latest source, not against guessed contracts:

- `fleet.vehicle` remains the canonical Unit master and supplies `fleetone_unit_id`, company, model, department/location and current driver bridge.
- `fleetone.pm.repair.code` remains the canonical Recall Repair Code and supplies cost code, component category, instructions and estimated hours.
- `fleetone.repair.order` remains the canonical repair transaction; Recall adds provenance only and creates one canonical Repair Job.
- `fleetone.vehicle.tickler` remains the canonical Tickler transaction; Recall adds provenance only.
- `fleetone.vendor` remains the canonical outside-repair vendor owner.
- `fleetone.maintenance.history` remains the read/history owner; Recall adds stored provenance through the Repair Order relationship.
- `fleetone_workshop` remains the internal execution/capacity owner. Recall does not create a second mechanic/workshop assignment engine.
- No #26+ addon is imported, depended on, or referenced by executable Recall source.

## Reconciliation result

`LATEST_SOURCE_RECONCILIATION: PASS` for source/static scope. Windows Odoo registry/view/database/runtime acceptance remains separate.

