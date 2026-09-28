
# FleetOne Transfer Runtime Acceptance

Run this only after replacing the old `fleetone_transfer` source with the corrected addon and restarting Odoo/update-app-list as appropriate.

Minimum acceptance sequence:

1. Upgrade/install `fleetone_transfer` on the actual FleetOne database with Odoo test mode enabled when practical.
2. Confirm registry loads `fleetone.inventory.transfer` and `.line` plus the Stock/Tracker extensions.
3. Open FleetOne → Inventory → Operations → Inventory Transfers; verify List/Search/Form rendering.
4. Create two enabled internal FleetOne inventory locations in the same company and an Active Part with known stock at the source.
5. Create Draft transfer, add Part/quantity, use Check Availability, then Mark Ready.
6. Post Transfer. If Odoo returns an intermediate stock wizard, complete it and use Sync Stock Result.
7. Verify Odoo Picking is Done, source quantity fell, destination quantity rose by exactly the same amount, source FleetWise average cost did not change, and destination FleetWise average cost matches weighted-average calculation.
8. Verify one immutable `fleetone.inventory.transaction` Transfer row exists per line and links the exact Stock Move/Picking.
9. Verify Posted header/lines cannot be altered or deleted through ordinary UI/RPC; verify Viewer/Auditor are read-only and company rules prevent cross-company visibility.
10. Render/print Inventory Transfer Evidence and test smart buttons/row buttons.
11. Upgrade the same addon a second time to prove idempotent XML/data loading.

Do not mark runtime complete based only on module state `installed`; the stock/WAC/security/UI evidence above is part of the hard gate.

