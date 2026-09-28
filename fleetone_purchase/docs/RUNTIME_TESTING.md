
# FleetOne Purchase — Windows Odoo 19 Runtime Acceptance

This artifact has source/static validation only. The prepared Odoo tests have not been executed here.

Required acceptance on the user's Windows Odoo 19 test environment:

1. Place the complete `fleetone_purchase` folder on the FleetOne addons path with predecessors #1–#17 already installed.
2. Restart Odoo and Update Apps List.
3. Fresh-install `fleetone_purchase` on a disposable database. Require zero registry/view/XML/ACL/constraint traceback.
4. Run module `post_install` tests and require a positive test count with zero failures/errors.
5. Create a manual Draft PO, save it incomplete, complete Vendor/Location/Part lines, Check and Issue. Verify inventory does not change merely because the PO was issued.
6. Receive one PO fully; verify Odoo Picking Done, Inventory Master operational WAC, immutable `purchase` transaction, receipt audit evidence and vendor history.
7. Receive another PO partially; verify Odoo backorder, FleetOne Partial status, only actual quantity/cost posted, then receive remaining balance and verify Closed.
8. Exercise manager Close Remaining on an unreceived balance and verify issued ordered quantity is preserved while short-close reason/evidence is recorded.
9. Exercise Automated PO for low-stock Parts: select/unselect rows, Create PO, Create Quick Receipt and Low Stock report.
10. Verify Purchase Viewer/User/Auditor/Manager boundaries and cross-company isolation.
11. Upgrade once, then repeat upgrade/idempotency validation. Only then may runtime completion be claimed.

If a runtime traceback occurs, repair must be bounded to the proven root cause. Do not reopen architecture, remove features or launch an unbounded Codex loop.

