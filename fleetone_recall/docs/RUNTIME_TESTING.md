# FleetOne Recall — Runtime Acceptance

Source/static validation does not prove Odoo registry/view/database behavior.

Required Windows acceptance:

1. Replace the complete `fleetone_recall` folder; do not merge partial files from the tutorial scaffold.
2. Restart the target Odoo 19 service and update the Apps list if required.
3. Install/activate on a disposable test database first.
4. Require a clean registry load: no traceback, invalid model, identifier truncation/collision, constraint, ACL/rule, XML ID or view compilation error.
5. Execute Recall tests with a positive test count and zero failures/errors.
6. Smoke-test campaign creation, Select Units, Ready, Repair-Order generation, Tickler generation, source completion sync, manager Skip, close/cancel, vehicle smart buttons, Repair/Tickler backlinks, Maintenance History provenance and both PDFs.
7. Verify Viewer/User/Auditor/Manager/Admin and cross-company denial at backend level.
8. Perform first upgrade and repeated upgrade/idempotency validation.

If runtime fails, use the **first real traceback** as evidence. Repair only that root-cause family; do not redesign the addon or weaken tests/security to obtain PASS.

