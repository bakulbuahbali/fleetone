# FleetOne Inventory — Baseline Reconciliation

## Original active source shape

The user-supplied active #13 source contained **12 non-backup files** after excluding digit-0 basenames. It was predominantly Odoo scaffold plus a detailed planned folder/business structure rather than a functioning Inventory engine.

Active business intent identified from README/folder structure:

- Part Master and Odoo Product bridge;
- multi-location Inventory Master and Bin/Shelf;
- Adjustment;
- Quick Receive;
- Return Inventory;
- Supplies Issue;
- Transfer;
- low-stock / automated PO intent;
- immutable transaction history;
- Purchase/Stock/Repair/Employee/Vendor integration intent.

## Reconciliation rule

The published 40-addon order is authoritative for executable ownership. Therefore:

- #13 implements Part, Inventory Master, Bin/Shelf, Adjustment, standalone Quick Receive, Return and immutable transaction evidence.
- #16 owns Transfer.
- #17 owns Supplies.
- #18 owns Purchase/PO Receipt/Automated PO.
- #22 owns Repair Order part consumption.

This is not feature deletion; it is `MOVE_TO_NAMED_OWNER` / `DEFER_WITH_CONTRACT` to preserve one-way dependency direction.

## Backup rule

All basenames beginning with digit `0` are excluded from the production package by user instruction. They are not treated as active source and are not needed to claim active feature preservation.

