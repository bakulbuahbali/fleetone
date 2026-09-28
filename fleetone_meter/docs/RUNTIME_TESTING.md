# FleetOne Meter — Runtime Testing Gate

Source/static validation is necessary but not sufficient. The final acceptance test must be executed against the user's actual Windows Odoo 19 Community instance with FleetOne #1-#11 installed.

## Recommended runtime sequence

1. Replace the target `fleetone_meter` folder with the exact delivered package; ensure there is no double nesting.
2. Confirm `fleetone_meter/__manifest__.py` reports version `19.0.2.0.0`.
3. Restart the intended Odoo 19 service/process.
4. Update Apps List.
5. Install `fleetone_meter` on the actual FleetOne database.
6. Verify Meter menus/forms/searches load and the Unit/Tracker/Documents inherited views open without ParseError.
7. Exercise Record Reading, Post, Reset/Void security, Create New Meter, native odometer trace, Tracker transfer bridge, Documents, and multi-company access with appropriate roles.
8. Run the included Odoo post-install tests in a disposable/test database or with the user's normal tagged-test procedure.
9. Only after successful execution mark runtime PASS.

## Current package truth

- `RUNTIME_EXECUTED: NO`
- `WINDOWS_ODOO_INSTALL_VALIDATED: NO`
- `ODOO_TESTS_EXECUTED: NO`

If a real traceback occurs, repair only the proven root cause and scan sibling files for the same defect class. Do not redesign or simplify the addon to make a traceback disappear.

