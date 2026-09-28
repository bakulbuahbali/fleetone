# FleetOne Inventory — Runtime Testing

Source/static validation is intentionally separate from Windows Odoo runtime acceptance.

Recommended acceptance sequence:

1. Replace the old `fleetone_inventory` folder with the single addon root from the delivered ZIP; avoid double nesting.
2. Confirm `fleetone_inventory/__manifest__.py` version is `19.0.2.0.0`.
3. Restart the user's Odoo 19 service/process.
4. Update Apps List.
5. Install/activate `fleetone_inventory` after completed addons #1–#12.
6. Execute tagged `/fleetone_inventory` tests in a disposable database when practical.
7. Smoke: Part → Inventory Master → Bin; Quantity Adjustment; Part Cost Adjustment; Quick Receive; Vendor Return; history; stock navigation; security roles; reports; low-stock search/activity.
8. Upgrade the installed addon and repeat critical smoke to prove idempotence.

If runtime produces a traceback, repair only the proven root cause and related defect class. Do not reopen architecture or weaken preservation/security to obtain a green install.

