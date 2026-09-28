
# FleetOne Tire — Runtime Testing

This delivered package is source/static validated only. It is not yet runtime-validated on the user's Windows Odoo database.

Recommended acceptance sequence:

1. Replace the old `fleetone_tire` directory with the single addon root from the ZIP; avoid double nesting.
2. Confirm `__manifest__.py` version `19.0.2.0.0`.
3. Restart Odoo and Update Apps List.
4. Install/activate after completed addon #18 `fleetone_purchase`.
5. Require a clean registry/module load with no missing XML ID, invalid inherited view, ACL/rule, model-field or Constraint error.
6. Execute tagged `/fleetone_tire` tests on a disposable database when practical.
7. Smoke: configure Definition/Manufacturer/Inventory+mounted Locations; create Tire; Mount; Rotate; Dismount; Transfer; inspect; Flat; Retread; bulk Unit inspection; Scrap; Tire Card/Barcode; Vendor/Part/Purchase/Fuel navigation.
8. Verify a posted Meter reading (including one generated from a posted Fuel Ticket) increments only Tires mounted on that Unit and preserves mileage across Meter replacement continuity.
9. Verify Purchase serialization cannot exceed received Tire-part quantity and does not create a new receipt/stock quantity.
10. Upgrade once, then repeat the critical smoke to prove upgrade/idempotence.

If runtime produces a traceback, future repair must be bounded to that proven root cause and related defect class. Architecture/model ownership/security must not be reopened merely to obtain a green install.

