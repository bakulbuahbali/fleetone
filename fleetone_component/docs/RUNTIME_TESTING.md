# FleetOne Component — Windows Odoo 19 Runtime Acceptance

This package is source/static validated only. Runtime must be proven separately on the user's Odoo 19 Community installation.

Required acceptance sequence:

1. Keep the finished predecessor addons `fleetone_base`, `fleetone_security`, `fleetone_vendor`, `fleetone_cost`, and `fleetone_vehicle` installed/available.
2. Replace/extract the complete corrected `fleetone_component` folder on the configured addons path.
3. Restart Odoo if Python source changed, then Update Apps List.
4. Fresh-install on a disposable/test database and require zero registry, Python, XML, ACL, rule, missing-model, missing-field, or view compilation failures.
5. Run module tests and require a positive test count with zero failures/errors.
6. Smoke the business lifecycle as Component Manager/Installer: create Code/Template → Registry Draft → Receive → Install on managed Unit → add component reading/document → Remove → reinstall → Replace → Scrap after removal.
7. Verify a reader cannot create/modify lifecycle data; verify event/reading rewrite/delete is blocked from RPC/UI.
8. Verify Unit form smart buttons, derived Engine/Transmission/Battery, Registry statusbar/actions, every browsed model search/list/form, settings, and analysis views.
9. Enable Stock/Maintenance integration settings and verify bounded bridge behavior; disable them and verify no component event is created.
10. Upgrade the addon and repeat a second upgrade/idempotency test before declaring runtime completion.

Any traceback must be repaired against the proven root cause only. Codex, if explicitly used, remains bounded by Hard Gate 14.




