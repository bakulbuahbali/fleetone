# FleetOne Dashboard — Full Structural Inventory

## Active original baseline

After excluding every digit-prefixed basename, the supplied Dashboard folder contains 14
active files. Most are standard Odoo tutorial scaffold. The executable FleetOne business
contracts are:

1. `fleetone.tracker.unit._prepare_dashboard_bridge_payload()` with eight keys;
2. `fleetone.tracker.rate.dashboard.bridge`, including its original twelve fields,
   average computation and `rebuild_snapshot()`;
3. historical ACL external ID `access_fleetone_dashboard_fleetone_dashboard`.

The active `models/__init__.py` attempted `from . import tracker_rate_dashboard_bridge.py`,
which is invalid Python module import syntax for Odoo; the final build corrects it without
removing the bridge.

## Final owned persistent models

1. `fleetone.dashboard.workspace` — governed presentation workspace and dashboard RPC service.
2. `fleetone.dashboard.tile` — fixed-source KPI/card presentation definition.
3. `fleetone.dashboard.metric.snapshot` — immutable generated metric/trend evidence.
4. `fleetone.dashboard.refresh.run` — immutable refresh execution evidence.
5. `fleetone.dashboard.saved.view` — user/company period preferences.
6. `fleetone.tracker.rate.dashboard.bridge` — preserved Tracker revenue dashboard snapshot bridge.

## Transient models

- `fleetone.dashboard.period.wizard`
- `fleetone.dashboard.refresh.wizard`
- `fleetone.dashboard.export.wizard`

## Extensions / abstract helpers

- `fleetone.tracker.unit` — exact original Dashboard payload + dashboard navigation.
- `res.config.settings` — auto-refresh, retention and default period.
- `report.fleetone_dashboard.report_dashboard_workspace_document` — report-value provider.

## UI / operational assets

Two seeded enterprise Workspaces and twenty fixed-source tiles; custom OWL client action;
Search/List/Form for all six persistent models; Pivot/Graph for metric snapshots, refresh
runs and Tracker revenue dashboard; statusbar/header/smart/body/One2many row buttons;
period/refresh/export wizards; Settings; Tracker smart navigation; PDF summary; native CSV;
hourly refresh cron; security groups/ACL/rules; docs; deterministic validators; negative
mutation tests; prepared Odoo tests.

