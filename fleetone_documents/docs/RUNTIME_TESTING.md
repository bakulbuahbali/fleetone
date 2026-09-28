# FleetOne Documents — Runtime Testing

This package is source/static validated only.

## Required Windows acceptance

1. Put the complete `fleetone_documents` folder on the same Odoo 19 Community addons path as finished FleetOne #1–#9.
2. Restart Odoo, update Apps List, and install `fleetone_documents` on a test/disposable database first.
3. Require clean registry/model/XML/security/SQL-view loading with no traceback.
4. Open Documents and verify Document, Version, Type, Tag and compatibility list/form/search views.
5. Create a Unit document; upload multiple files; mark a current version; open/download evidence.
6. Create Driver and Driver License/Certification/Medical/Training evidence and verify smart-button navigation.
7. Create Unit License/Vehicle License/Permit evidence and verify #9 navigation.
8. Verify restricted/confidential visibility using ordinary User, Officer, Auditor and Manager roles.
9. Verify direct state write is rejected while controlled Officer actions work.
10. Verify non-draft reassignment is Manager-only and chatter captures the reason.
11. Verify company isolation across at least two allowed-company scenarios.
12. Trigger the expiry-refresh cron and verify stored expiry/compliance fields and review activities.
13. Run module tests with `--test-enable` and require zero failures/errors.
14. Perform first upgrade and repeated upgrade/idempotency checks.

A runtime traceback should trigger one bounded root-cause repair. Do not redesign the architecture or delete contracts to make an install pass.

