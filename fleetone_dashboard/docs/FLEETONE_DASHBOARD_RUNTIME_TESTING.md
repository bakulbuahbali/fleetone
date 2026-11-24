# FleetOne Dashboard — Runtime Acceptance

Source/static validation is not Odoo runtime acceptance. Required target-environment checks:

- fresh install and upgrade on Odoo 19 CE;
- compile/load all security, seed, views, client action, QWeb and assets;
- run all prepared Dashboard tests;
- open every Search/List/Form and Pivot/Graph view;
- open the OWL Fleet Command Center in a real browser and switch Workspace/period;
- verify KPI values, Reporting trends, Alert triage and recent report runs;
- refresh Dashboard and verify immutable Refresh Run/Metric Snapshot evidence;
- verify repeated Tracker bridge rebuild is idempotent;
- verify Viewer/Analyst/Auditor/Manager role matrix and multi-company isolation;
- verify source drill-down does not bypass predecessor access;
- render PDF and download CSV;
- execute hourly cron and at least one upgrade/idempotency cycle.

If runtime fails, consume the earliest exact traceback and fix only the proven
Dashboard-owned root cause. Maximum two bounded correction cycles per failure family.

