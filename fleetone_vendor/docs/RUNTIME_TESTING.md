
# FleetOne Vendor — Windows Runtime Acceptance

This package has been source/static validated only.  ChatGPT has not installed
or upgraded it on the user's Windows Odoo database.

Required acceptance before declaring `fleetone_vendor` DONE at runtime:

1. Install completed `fleetone_base`, then completed `fleetone_security`.
2. Place this complete `fleetone_vendor` folder on the Odoo 19 CE addons path.
3. Update Apps list and install on a disposable/test database first.
4. Require clean registry/module/view/security/data/cron load with no traceback.
5. Run the prepared `post_install` tests with a positive executed-test count and
   zero failures/errors.
6. Smoke Vendor Directory, partial ZIP locator, Price Level, Terms, Tax Code,
   Contract lifecycle, Service Rating workflow, Vendor History, smart buttons,
   One2many buttons, and role/company boundaries.
7. Upgrade the addon once, then repeat the upgrade to prove idempotency.
8. Only then install/upgrade the intended working database.

If a Windows traceback occurs, correction must be bounded to the proven root
cause.  Do not restart the old multi-baseline/reconciliation workflow.

