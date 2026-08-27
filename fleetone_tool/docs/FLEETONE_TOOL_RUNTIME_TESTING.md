# FleetOne Tool — Runtime Acceptance Plan

Source/static validation must be followed by real Odoo 19 acceptance.

1. Back up the database and replace the complete `fleetone_tool` folder.
2. Restart Odoo, update Apps List if required, then install/upgrade `fleetone_tool`.
3. Require clean registry, schema, security, data and view compilation.
4. Execute the prepared `fleetone_tool` post-install test suite and require zero FAIL/ERROR.
5. Operator smoke: create Tool Kit → activate → create custody for Employee and/or Unit → load kit/add serialized Tools → Issue → partial Return → final Return.
6. Damaged return must move the serialized Tool through #30 to Maintenance.
7. Missing action must require Manager and move the serialized Tool to Lost with immutable evidence.
8. Verify Tool Inventory current/history/preferred-kit relations, Tracker Tool Assignment bridge and all predecessor smart navigation.
9. Verify Viewer/User/Auditor/Manager boundaries and multi-company rules from backend, not only button visibility.
10. Render Tool Custody/Handover PDF and execute overdue cron/activity once.
11. After successful fresh install, perform an upgrade/idempotency run.

If runtime fails, consume the earliest exact traceback. Correct only that root-cause family. Codex is limited to two bounded correction cycles for the same failure class.
