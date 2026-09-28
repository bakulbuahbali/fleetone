
# FleetOne Supplies — Runtime Acceptance

Source/static completion is not runtime completion.

Required acceptance on the user's Odoo 19 Community environment:

1. Confirm completed predecessor addons are installed, including #16 `fleetone_transfer`; verify direct dependencies declared by Supplies resolve to the expected FleetOne versions.
2. Replace the old `fleetone_supplies` folder with the delivered single addon root; avoid double nesting.
3. Confirm `fleetone_supplies/__manifest__.py` reports `19.0.2.0.0`.
4. Restart the correct Odoo 19 service/process, Update Apps List and install `fleetone_supplies` on a disposable/test database first.
5. Require clean registry/module load with no Python/XML/ACL/record-rule/view/constraint error.
6. Verify dedicated Supplies Viewer/User/Auditor/Manager role behavior; specifically prove an Inventory-only user cannot create a Supplies Issue.
7. Configure Default Supplies Source, Consumption Location and optional default Cost Code / Unit-required policy.
8. Create an Active FleetOne Employee / Driver recipient (non-driver employee is valid), an Active Part and sufficient stock at the source location.
9. Execute Draft → Check Availability → edit quantity/source → Check again and verify stale readiness evidence is refreshed; then Mark Ready.
10. Post the issue; confirm Odoo Picking/Move is Done and source physical quantity decreases without a Repair Order.
11. Confirm one immutable `fleetone.inventory.transaction` row per Part with `transaction_type='supplies'`, negative business quantity, source before/after, captured source WAC and Stock evidence links.
12. Confirm source FleetWise average unit cost is preserved after consumption and posted issue value equals actual quantity × captured source WAC.
13. Test Odoo Stock wizard handoff where tracking/packages/backorders return an intermediate wizard; after completing Stock, use **Sync Stock Result**.
14. Verify a partial/mismatched existing Supplies ledger is rejected as a corruption signal rather than silently marked Posted.
15. Verify posted header/lines are immutable except the predecessor-approved Internal Note behavior; completed Stock cannot be cancelled/reset from Supplies.
16. Verify multi-company isolation and wrong-company recipient/location/Part rejection.
17. Verify Header List/Search/Kanban/Form, Line List/Search/Pivot/Graph, Driver/Part/Unit smart navigation, Stock back-navigation and QWeb Issue Note.
18. Run all tagged post-install tests, then first upgrade and repeated upgrade/idempotency tests.

If runtime produces a traceback, repair only the proven root cause and scan for the same defect class. Do not reopen architecture, weaken security/preservation, or start an unlimited Codex loop.

