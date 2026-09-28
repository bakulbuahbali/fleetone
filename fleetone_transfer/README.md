
# FleetOne Inventory Transfer — Odoo 19 Community

`fleetone_transfer` is addon #16 in the FleetOne development order. Its business ownership is **Transfer Inventory Transaction**, not Unit Tracker relocation. FleetWise Documentation Version 6 describes a three-step transfer: choose the source and receiving inventory locations, choose Parts and quantities, then post the Transfer Transaction so inventory is updated. After posting, the transaction is closed/immutable and the receiving location's Part cost is calculated on a weighted-average basis.

## Authoritative boundaries

- Platform: Odoo 19 Community.
- FleetOne is standalone; no Core247 dependency.
- Backup rule: every basename beginning with `0` is excluded from the active baseline.
- Physical quantity authority: Odoo Stock Picking / Stock Move / Stock Quant.
- Part and location inventory profile authority: `fleetone_inventory` (`fleetone.part`, `fleetone.inventory.master`).
- FleetOne historical business evidence: immutable `fleetone.inventory.transaction` with `transaction_type='transfer'`.
- Unit movement authority remains `fleetone_tracker`; this addon preserves the old tracker bridge API but does not automatically move a Unit when inventory is transferred.

## Enterprise workflow

Draft → Ready → Waiting for Odoo Stock (only when Odoo requires an intermediate stock action) → Posted. Managers may Cancel an unposted transfer and reset Ready/Cancelled documents to Draft. Posted transfers are immutable evidence; corrections must be performed through a new controlled stock transaction rather than rewriting history.

The form provides Check Availability, Mark Ready, Post Transfer, Sync Stock Result, Cancel and Reset actions; statusbar; Odoo Transfer, Transaction History, Source Stock and Destination Stock smart buttons; One2many row buttons for Part/source/destination/stock-move navigation; and a printable Transfer Evidence report.

## Weighted average cost

A transfer carries the source location's FleetWise average Part cost. Source unit cost does not change simply because quantity leaves. At the destination, the new FleetWise operational average cost is calculated from existing destination quantity/value plus transferred quantity/value. This is operational FleetWise evidence only and does **not** replace Odoo financial stock valuation/accounting.

## Validation status

The packaged source includes deterministic source validation and post-install Odoo tests. ChatGPT has not executed the user's Windows Odoo runtime, so source/static PASS and runtime PASS are deliberately separate gates. See `CODEX_REPORT.md` and `docs/RUNTIME_TESTING.md`.

