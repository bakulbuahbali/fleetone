# FleetOne License & Certification — Runtime Testing

Source/static validation does not execute the user's Windows Odoo registry or PostgreSQL database.

Recommended acceptance sequence after replacing the addon folder:

1. Restart the correct Odoo 19 service if Python/model files changed.
2. Update Apps List.
3. Install `fleetone_license_cert` on the intended database.
4. Confirm model/view/menu/security registry load without traceback.
5. Create License Type and Certification Type test masters.
6. From an existing FleetOne Driver, create Driver License, Certification, Medical and Training evidence.
7. Exercise Activate, Suspend, Renew, Pass/Fail, Medical result and Training completion actions.
8. Verify direct state write is blocked, User is self/read-only, Officer is company-scoped, Auditor is read-only, Manager governs masters/cancellation.
9. Verify expiry decorations, Driver smart buttons and One2many row Open actions.
10. Run addon tagged tests on a disposable database when feasible.
11. Run at least one upgrade pass and reopen key views.
12. Only after real evidence update `WINDOWS_ODOO_INSTALL_VALIDATED` / runtime status.

Do not mark runtime PASS from the source validator alone.

