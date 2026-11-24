# FleetOne Dashboard — Odoo 19 Community

`fleetone_dashboard` is FleetOne addon **#37 of 40**. It is the visualization and KPI
command-center layer above `fleetone_reporting` #36. It consumes stable Reporting KPI
snapshots/facts, Alert evidence and the original Tracker Dashboard bridge without moving
ownership of Unit, Driver, Tracker, PM, Repair, Fuel, Inventory, Insurance, Compliance,
Alerts or Reporting records.

## Enterprise scope

The addon provides governed Dashboard Workspaces, configurable fixed-source KPI Tiles,
immutable Dashboard Metric Snapshots, immutable Refresh Run evidence, personal Saved
Views, the preserved `fleetone.tracker.rate.dashboard.bridge`, an Odoo-native OWL client
action, native Search/List/Form/Pivot/Graph surfaces, PDF/CSV summaries, scheduled
refresh, multi-company security and source drill-down.

Dashboard tiles are intentionally fixed adapters. Administrators select known Reporting
KPIs or named Dashboard sources; they cannot inject arbitrary model names, textual domains,
Python expressions, `safe_eval`, or server-action code. Aggregates may use bounded `sudo()`
inside the Dashboard service for the selected company, while every drill-down action is
returned to the current user without sudo so predecessor ACLs and record rules remain
authoritative.

## Preservation

The active original Dashboard source is mostly Odoo tutorial scaffold, but two business
contracts are preserved and hardened:

- `fleetone.tracker.unit._prepare_dashboard_bridge_payload()` with all eight original keys;
- `fleetone.tracker.rate.dashboard.bridge` with all original fields and
  `rebuild_snapshot()` behavior, now idempotent, company-governed and enriched with actual
  revenue/variance from Reporting #36.

Historical ACL XML ID `access_fleetone_dashboard_fleetone_dashboard` is retained and
repointed to the real Workspace read permission. Every basename beginning with a digit is
excluded as user-declared backup.

## Runtime boundary

This source package is statically validated and contains prepared Odoo tests. Fresh
install, upgrade, OWL rendering, client-action RPC, scheduler, PDF rendering, CSV download,
security matrix and browser workflow must still be proven in the user's Odoo 19 CE runtime.



## Digital Inspections 19.0.3.0.0

This full addon is included in the seven-addon Digital Inspections batch. Read README_UPGRADE_ID.md, MANUAL_DIGITAL_INSPECTIONS_ID.md and UAT_DIGITAL_INSPECTIONS_ID.md in the package root. AlertOne integration is deferred. Runtime acceptance on the target Odoo 19 database is required.


## Import recovery 19.0.3.0.1

Removes a dangling Python import from models/__init__.py. Digital Inspection OWL assets and Reporting-owned analysis are retained. See README_PERBAIKAN_ID.md in this delivery package.

