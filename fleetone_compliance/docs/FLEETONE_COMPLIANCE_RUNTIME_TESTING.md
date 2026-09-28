# FleetOne Compliance — Runtime Acceptance

This package does not claim Windows Odoo runtime PASS. Real acceptance must be run
against the user's Odoo 19 Community service/database after replacing the complete
addon folder.

## Required acceptance sequence

1. Restart Odoo, refresh Apps if required, then install/activate
   `fleetone_compliance` and require clean registry/schema/security/data/view load.
2. Execute the prepared `fleetone_compliance` post-install tests and require every
   discovered test method to execute without ERROR/FAIL.
3. Smoke the operator lifecycle: assign Requirements to Unit/Driver/Employee/Contract;
   submit/evaluate/review; create an Audit; expand Checklist Items; record Pass,
   Observation, N/A and Fail; verify Finding creation; corrective action and closure;
   Incident lifecycle; Policy version lifecycle; Certificate issue/suspend/resume/revoke.
4. Render both QWeb reports and run both scheduled cron methods.
5. Verify Viewer/Officer/Auditor/Manager boundaries and cross-company rejection through
   backend methods, not only button visibility.
6. Verify predecessor smart buttons on Unit, Driver, HR Employee, Tracker, Contract,
   Insurance Policy and Repair Order.
7. Run at least one upgrade/idempotency cycle after a successful fresh install.

If runtime fails, fix only the earliest proven Compliance-owned root-cause family.
Do not modify predecessor addons or Odoo core without direct evidence. Codex, if used,
gets at most two bounded correction cycles for one failure family under Hard Gate 14.

