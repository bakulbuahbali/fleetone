# FleetOne Inventory — Feature Preservation Matrix

| Original active intent | Corrected decision | Result |
|---|---|---|
| Part Master / Odoo product integration | KEEP_AND_HARDEN | `fleetone.part` over `product.product`; no parallel product stock authority. |
| Multi-location inventory | KEEP_AND_HARDEN | Inventory Master per Part/internal location using Odoo quant data. |
| Bin/Shelf per location | KEEP_AND_HARDEN | `fleetone.inventory.bin`; location/company/enablement checks. |
| Qty On Hand / availability | KEEP_AND_HARDEN | Derived from Odoo `stock.quant` / product stock context. |
| Low / High level | KEEP_AND_HARDEN | Per-location policy + searchable Low Stock + suggested reorder. |
| Primary/alternate vendor | KEEP_AND_HARDEN | Qualified `fleetone.vendor` Parts Suppliers. |
| Average Part Cost | KEEP_AND_HARDEN | Controlled FleetWise location weighted-average cost + before/after evidence. |
| Adjustment | KEEP_AND_HARDEN | Quantity via Odoo inventory mode; Part Cost via controlled location cost update. |
| Quick Receive | KEEP_AND_HARDEN | One-step incoming Odoo Picking + freight/tax snapshot + weighted average. |
| Return Inventory | KEEP_AND_HARDEN | Outgoing Odoo Picking + return unit cost + controlled remaining weighted average. |
| Inventory Transaction history | KEEP_AND_HARDEN | Immutable business evidence linked to stock evidence/source owner. |
| Transfer Inventory | MOVE_TO_NAMED_OWNER | `fleetone_transfer` #16; transaction type/API reserved here. |
| Supplies employee issue | MOVE_TO_NAMED_OWNER | `fleetone_supplies` #17; transaction type/API reserved here. |
| Purchase / Receive PO / Automated PO | MOVE_TO_NAMED_OWNER | `fleetone_purchase` #18; no reverse dependency. |
| Low Stock / Automated PO intent | MERGE_WITHOUT_LOSS | Low-stock detection/activity owned here; PO generation is #18. |
| Repair Order part usage | DEFER_WITH_CONTRACT | #22 `fleetone_repair`; neutral Stock/FleetOne Part bridge already present. |
| Vehicle stock context | MERGE_WITHOUT_LOSS | `fleet.vehicle` smart navigation only; transfer remains #16. |
| Component stock integration | MERGE_WITHOUT_LOSS | Reuse Component-owned `stock.move.fleetone_vehicle_id`; no duplicate field owner. |
| Commented public controller/templates/demo | REJECT_WITH_REASON | Placeholder scaffold has no business capability and would create unjustified public attack surface. |
| Legacy `_sql_constraints` | REWRITE | Odoo 19 `models.Constraint` / Python validation; zero legacy blocks. |

**ORIGINAL_ACTIVE_FEATURE_LOSS: NONE** means every meaningful active business intent is implemented or assigned to a named owner. It is a source-preservation statement, not runtime completion.

