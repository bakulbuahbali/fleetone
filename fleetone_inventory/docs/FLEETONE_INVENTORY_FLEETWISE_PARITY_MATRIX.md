# FleetOne Inventory — FleetWise V6 Parity Matrix

FleetWise V6 pages 84–103 are the functional target for Inventory.

| FleetWise behavior | FleetOne Inventory adaptation | Status |
|---|---|---|
| Unlimited Parts at unlimited locations | Odoo products/quants + one FleetOne Inventory Master profile per Part/location | Implemented |
| Bin/Shelf Code inside inventory location | `fleetone.inventory.bin` | Implemented |
| Inventory Master review, not direct physical quantity editing | Quantity derived from Odoo Stock; policy editable; physical quantity changed only through controlled stock workflow | Implemented |
| Qty On Hand | Odoo `stock.quant` | Implemented |
| Part Cost / Average Cost | FleetWise location-level operational weighted average cost | Implemented |
| Low Level / High Level | Inventory Master fields + Low Stock status + suggested reorder | Implemented |
| Primary / alternate vendor | Qualified Parts Supplier fields | Implemented |
| Transaction history | Immutable `fleetone.inventory.transaction` + Odoo picking/move links | Implemented |
| Adjustment changes quantity or cost | Separate Quantity / Part Cost line modes | Implemented |
| Quick Receipt one-step receipt | Incoming Odoo Picking + commercial snapshot + weighted average | Implemented |
| Return Inventory | Outgoing Odoo Picking + cost snapshot | Implemented |
| Transfer transaction | Later owner #16 | Deferred with contract |
| Supplies transaction | Later owner #17 | Deferred with contract |
| Purchase / Receive PO | Later owner #18 | Deferred with contract |
| Automated PO from low stock | Low-stock signal here; PO creation later owner #18 | Split by published dependency ownership |

Odoo financial stock valuation/accounting remains authoritative; the FleetWise location average cost is an operational FleetOne value and does not post accounting journals.

