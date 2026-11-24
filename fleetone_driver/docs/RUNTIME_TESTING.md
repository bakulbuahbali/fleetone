

# FleetOne Driver — Runtime Testing

This package is source/static validated only until it is actually installed in the user's Odoo 19 Community environment.

## Required acceptance

1. Keep `fleetone_base`, `fleetone_security`, `fleetone_vendor`, `fleetone_cost`, `fleetone_vehicle`, and `fleetone_component` at their already accepted project versions.
2. Replace only the `fleetone_driver` source folder with this package.
3. Restart Odoo when Python source is already loaded, update the Apps list, then install `fleetone_driver` first on the intended test database.
4. Require a clean registry/module load: no traceback, invalid inherited XPath, missing XML ID, ACL/rule failure, database constraint error, or model-field error.
5. Run the module's `post_install` tests and require a positive test count with zero failures/errors.
6. Smoke-test Driver create → Activate → On Leave/Suspend → Reinstate → Terminate, structured notes, immutable history, HR sync, Contact navigation, Unit driver assignment, multi-company visibility, and role boundaries.
7. Perform upgrade and repeated upgrade/idempotency before freezing addon #7.

A runtime defect should trigger a bounded root-cause repair only; it must not reopen architecture or start an unbounded Codex loop.



