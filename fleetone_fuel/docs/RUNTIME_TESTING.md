


# FleetOne Fuel — Runtime Testing

Source/static validation does not execute the user's Windows Odoo registry/database.

1. Replace the old `fleetone_fuel` folder with the delivered package; avoid double nesting.
2. Verify `fleetone_fuel/__manifest__.py` reports `19.0.2.0.0`.
3. Restart the correct Odoo 19 Windows service.
4. Update Apps List.
5. Install/Activate **FleetOne Fuel Management**.
6. Confirm Fuel menus, Tank/Pump/Type/Ticket/Receipt/Import/Recovery and inherited Unit/Stock/Document/Settings views load.

Suggested smoke flow: configure a stockable fuel Part + FleetOne Inventory location; create Fuel Type, Tank and Pump; activate Tank/Pump; run Update Tank with a fuel-qualified Vendor and complete any Odoo stock wizard; create a Fuel Ticket with Unit meter; Validate → Tag/UnTag → Post; verify Tank stock decreases, Meter evidence and Inventory Transaction exist, MPG/GPH appears when a prior ticket exists; run controlled Void/Reverse; test Pump Interface CSV; run Recalculate and Recover; verify ordinary users cannot forge posted/import/recovery evidence.

If runtime produces a traceback, repair only the proven root cause and scan the package for the same defect class. Do not redesign ownership or weaken guards merely to install.
