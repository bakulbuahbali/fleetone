# FleetOne Violation — Runtime Acceptance

Source/static PASS is not runtime acceptance.

On the real Odoo 19 Windows environment: replace the complete addon folder, restart Odoo, update Apps List if needed, activate `fleetone_violation`, require clean registry/schema/security/data/view/report load, execute tagged post-install tests, then run operator smoke for Draft → Review → Confirm, point posting, settlement, appeal decisions, Paid/Close, Cancel/Reset point reversal, immutable evidence, Trip/Assignment/Tracker provenance, Payroll reference-only handling, two QWeb reports, multi-company rules, role boundaries, and cron activity deduplication.

Security smoke must attempt direct RPC writes to lifecycle/evidence fields, direct point/event creation, posted-settlement mutation, and post-confirm Driver/Unit identity changes.

If a traceback occurs, repair only the earliest proven #29-owned root-cause family. Preserve the Driver 11/8 + line 10/2 contracts and Tracker bridge. Do not patch predecessors/Odoo core without direct evidence. Codex, if used, is limited to two bounded correction cycles per failure family.
