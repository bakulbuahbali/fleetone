# FleetOne Payroll Time — Runtime Testing Boundary

Source validation cannot prove Odoo registry loading, database migrations, inherited-view XPath resolution, record-rule behavior under real users, QWeb rendering, or Windows service/database behavior.

## Required real-runtime gate

1. Replace the complete `fleetone_payroll_time` addon folder; do not overlay fragments.
2. Restart the actual Odoo 19 service and update Apps List when needed.
3. Confirm predecessors #1–#27 are installed and `fleetone_payroll_time` shows version `19.0.2.0.0`.
4. Install the addon on a disposable database first when possible; run Odoo tests.
5. Validate a manual workflow: create period + lines; create/approve Time Tracker; refresh productivity; validate; close with sign-off; verify closed rows cannot be edited.
6. Verify Repair Labor is reflected once and Workshop approved time is informational only.
7. Verify Driver/Employee/Unit/Repair/Workshop/Assignment/Trip/Tracker smart buttons and report PDFs.
8. Only after actual install/upgrade and smoke pass may `WINDOWS_ODOO_INSTALL_VALIDATED`, `WINDOWS_ODOO_UPGRADE_VALIDATED`, or `MOVE_READY` be changed to PASS/YES.

Current release truth: `RUNTIME_EXECUTED: NO`, `WINDOWS_ODOO_INSTALL_VALIDATED: NO`, `WINDOWS_ODOO_UPGRADE_VALIDATED: NO`, `MOVE_READY: NOT_YET_CLAIMED`.

