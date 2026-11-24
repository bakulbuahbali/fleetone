

# FleetOne Repair — Runtime Acceptance

## Current truth

`SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES` only after the packaged static gate passes.
`WINDOWS_ODOO_INSTALL_VALIDATED: NO`.
`ODOO_TESTS_EXECUTED: NO`.

Source success is not a runtime/frozen/production claim.

## Required Windows Odoo 19 acceptance sequence

1. Replace the entire old `fleetone_repair` directory with the single addon root from the ZIP;
   do not merge directories and do not create double nesting.
2. Confirm `fleetone_repair/__manifest__.py` version `19.0.2.0.0`.
3. Restart Odoo 19.0.20251214, Update Apps List, and activate `fleetone_repair`.
4. Create an **Inside Repair**: confirm default/required Repair Location, add multiple Repair
   Codes, multiple mechanic labor rows and Stock Parts.
5. Exercise Part `Issue → Pending Issue → validate Odoo Picking → Sync Issue`, then
   `Return → Pending Return → validate Picking → Sync Return`; verify immutable RO Part
   Transaction and FleetOne Inventory transaction evidence. Also test Cancel Pending before
   validation.
6. Create an **Outside Repair** with qualified Vendor, vendor labor and direct-from-vendor Part;
   close and verify one Vendor History service event.
7. Create RO from Due PM and confirm Service Level companion jobs; close completed jobs and
   verify only linked completed PM schedules are completed.
8. Create RO from Due Ticklers / Tickler Repair Package; close completed jobs and verify only
   linked completed Ticklers resolve.
9. Close with meter posting enabled and verify Meter creates posted source=`repair` evidence.
10. Reopen as Repair Manager and verify PM/Tickler/Stock/Meter historical evidence remains.
11. Verify Viewer/User/Auditor/Manager/Admin boundaries, multi-company rules and immutable
    evidence against direct write/unlink attempts.
12. Render the QWeb Repair Order PDF and inspect all four work areas and totals.
13. Run the prepared Odoo tests on a disposable database, then perform at least one module
    upgrade and repeat critical smoke for idempotence.

Under Hard Gate 14, any runtime defect must be root-caused first. A repair cycle may change
only the proven defect class and may not simplify functionality/security to obtain a green install.


