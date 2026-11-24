# FleetOne Fluid — Runtime Testing

Source/static validation does not execute the user's Windows Odoo registry/database.

## Install test

1. Replace the old `fleetone_fluid` directory with the delivered package; avoid double nesting.
2. Verify `fleetone_fluid/__manifest__.py` reports `19.0.2.0.0`.
3. Restart the correct Odoo 19 Windows service.
4. Update Apps List.
5. Install/Activate **FleetOne Fluid Management**.
6. Confirm menus, settings, Fluid Type/Ticket views and predecessor inherited views load without traceback.

## Suggested smoke flow

- create an External non-stock Fluid Ticket with Meter policy disabled or a valid Unit Meter;
- Validate → Tag/UnTag → Post;
- confirm Posted history and report;
- run Recover Fluid Tickets for that Unit/date scope;
- for stock-managed testing, configure an enabled FleetOne Inventory location + non-internal consumption location + Fluid Part with stock, then post a ticket and verify Odoo Stock Picking plus FleetOne Inventory Transaction evidence;
- exercise Manager Void/Reverse and verify physical reversal evidence;
- test a Document User linking evidence to the Fluid Ticket;
- verify a plain Fluid user cannot directly overwrite state/system evidence or delete Posted history.

If a runtime traceback appears, repair only the proven root cause and scan for the same defect class. Do not redesign architecture or weaken the guardrails merely to make installation pass.


