# FleetOne Inventory — Model Ownership

| Contract | Decision | Owner / treatment |
|---|---|---|
| `product.product` | REUSE | Odoo Product remains canonical stockable product. FleetOne adds Part profiles and identity guard only. |
| `stock.quant` | REUSE | Odoo physical on-hand/reserved inventory authority. |
| `stock.move` | EXTEND | Add `fleetone_part_id`; reuse Component-owned `fleetone_vehicle_id`; compatibility alias only. |
| `stock.picking` | EXTEND | Evidence links to Quick Receive / Vendor Return and neutral Unit context. |
| `stock.location` | EXTEND | FleetOne inventory enablement, Inventory Code, Bin/Shelf relation and vehicle-yard metadata for later transfer. |
| `fleetone.part` | KEEP_AND_HARDEN | FleetOne Part profile over canonical Odoo Product. |
| `fleetone.inventory.bin` | KEEP_AND_HARDEN | FleetWise Bin/Shelf master per FleetOne-enabled location. |
| `fleetone.inventory.master` | KEEP_AND_HARDEN | Canonical Part/location stocking policy and FleetWise location average cost. |
| `fleetone.inventory.adjustment` + line | KEEP_AND_HARDEN | Quantity and Part Cost adjustment workflow. |
| `fleetone.inventory.quick.receive` + line | KEEP_AND_HARDEN | Standalone one-step Quick Receive. |
| `fleetone.inventory.return` + line | KEEP_AND_HARDEN | Supplier return workflow. |
| `fleetone.inventory.transaction` | KEEP_AND_HARDEN | Immutable FleetOne business evidence; not a duplicate stock ledger. |
| Inventory Transfer | MOVE_TO_NAMED_OWNER | #16 `fleetone_transfer`. |
| Supplies Issue | MOVE_TO_NAMED_OWNER | #17 `fleetone_supplies`. |
| Purchase Order / PO Receipt / Automated PO | MOVE_TO_NAMED_OWNER | #18 `fleetone_purchase`. |
| Tire inventory specialization | DEFER_WITH_CONTRACT | #19 `fleetone_tire`. |
| Repair part consumption | DEFER_WITH_CONTRACT | #22 `fleetone_repair`. |

`fleet.vehicle` remains the sole Unit master. `fleetone.vehicle.master` is never recreated.

