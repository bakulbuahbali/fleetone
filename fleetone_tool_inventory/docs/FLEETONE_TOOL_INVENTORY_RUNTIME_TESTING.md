# FleetOne Tool Inventory — Runtime Acceptance

Source/static validation is not Windows Odoo acceptance.

Required sequence:
1. replace the complete addon folder with this package;
2. restart Odoo and update Apps List;
3. install/activate `fleetone_tool_inventory` on a disposable/current test DB;
4. require registry, schema, security, data and all views to load;
5. run tagged post-install tests and require all discovered Tool Inventory tests to execute without ERROR/FAIL;
6. smoke Draft → Available → Maintenance, movement, inspection, calibration, physical count, Lost/Recover/Retire, immutable evidence, reports and role/company boundaries;
7. verify Employee/Unit/Tracker smart buttons;
8. perform an upgrade/idempotency run after successful fresh install.

When addon #31 is later installed, separately verify its Tool Kit/Assignment engine calls #30 hooks and that no duplicate/fake relations are introduced.

If runtime fails, repair only the earliest proven #30-owned failure family. Maximum two bounded correction cycles per failure class; do not weaken tests/security or mutate predecessors to force a pass.
