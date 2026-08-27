# FleetOne Base — Runtime Testing

This package has been source/static validated only. The Odoo test files are present but have **not** been executed by ChatGPT against the user's Windows Odoo database.

## Required Windows acceptance

1. Place the complete `fleetone_base` folder on an Odoo 19 Community addons path.
2. Update the Apps list and install FleetOne Base on a disposable/test database first.
3. Require a clean module load with no traceback, ERROR/CRITICAL registry failure, invalid view, missing XML ID, constraint-definition failure, or ACL/rule load error.
4. Run the module's `post_install` tests and require a positive test count with zero failures/errors.
5. Verify the FleetOne menu, all ten Base masters, Unit Master tabs/list/search, partner FleetOne tab, company System Control, FleetOne settings, Highway Tax Create Monthly Rates, controlled Replace & Delete, and role boundaries.
6. Perform a first upgrade and repeated upgrade/idempotency test before calling the addon runtime-validated.

If Windows installation returns a traceback, repair must be bounded to the proven root cause and must not restart a broad architecture/reconciliation loop.
