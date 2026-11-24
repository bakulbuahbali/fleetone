
# FleetOne Contract — Runtime Acceptance

After replacing the complete addon folder, restart Odoo, update Apps List, then
install `fleetone_contract`. Require successful registry/schema/security/data/
view load. Execute prepared tests, then perform operator smoke for Draft,
Activate, Hold/Resume, Unit coverage, Primary Contract Code, Tracker bridge,
Vendor Contract bridge, Assignment/Trip/Repair/Tool/Purchase references,
Renewal, closure/cancellation, notice cron, report render, multi-company record
rules and backend anti-bypass behavior. Finally run an upgrade/idempotency test.

If a traceback occurs, fix only the earliest proven #32 root-cause family and
rerun the same failed stage. Codex is limited to two bounded correction cycles
per failure class.

