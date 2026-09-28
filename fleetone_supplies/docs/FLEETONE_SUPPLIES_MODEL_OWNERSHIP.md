
# FleetOne Supplies — Model Ownership

| Contract | Decision | Canonical owner / treatment |
|---|---|---|
| `fleetone.supplies.access.mixin` | ADD | `fleetone_supplies`; backend role helper only. |
| `fleetone.supplies.tx` | KEEP/IMPLEMENT PUBLISHED OWNER | `fleetone_supplies`; non-RO employee issue header/workflow. |
| `fleetone.supplies.tx.line` | KEEP/IMPLEMENT PUBLISHED OWNER | `fleetone_supplies`; Part quantity, analytics, readiness and posting evidence. |
| `fleetone.inventory.document.mixin` | REUSE | `fleetone_inventory`; sequence/state/audit foundation. |
| `fleetone.part` | REUSE + READ-ONLY EXTEND | `fleetone_inventory`; Supplies adds issue-history navigation only. |
| `fleetone.inventory.master` | REUSE | `fleetone_inventory`; source quantity/availability/location average cost. |
| `fleetone.inventory.transaction` | REUSE | `fleetone_inventory`; immutable business ledger, appended through protected owner API. |
| `stock.quant` | REUSE READ-THROUGH OWNER | Odoo Stock physical authority; Supplies never directly mutates it. |
| `stock.picking` / `stock.move` | REUSE + TRACEABILITY EXTEND | Odoo executes physical issue; Supplies adds protected owner links. |
| `stock.move.fleetone_part_id` | REUSE | `fleetone_inventory` bridge. |
| `stock.move.fleetone_vehicle_id` | REUSE | predecessor Component/Inventory contract; Supplies only supplies optional Unit context. |
| `fleetone.driver` | REUSE + READ-ONLY EXTEND | `fleetone_driver`; canonical FleetOne Employee / Driver recipient. |
| `hr.employee` | REUSE | Odoo HR optional linked identity; never a second recipient master. |
| `fleet.vehicle` | REUSE + READ-ONLY EXTEND | FleetOne canonical Unit master; optional context only. |
| `fleetone.department` | REUSE | `fleetone_base`. |
| `fleetone.cost.code` | REUSE | Base-owned master extended by Cost. |
| `fleetone.cost.tag` | REUSE | `fleetone_cost`; line analytics classification. |
| Inventory Transfer | KEEP WITH EXISTING OWNER | #16 `fleetone_transfer`; no direct API call/dependency. |
| Purchase / replenishment | MOVE_TO_NAMED_OWNER | #18 `fleetone_purchase`. |
| Tire lifecycle | MOVE_TO_NAMED_OWNER | #19 `fleetone_tire`. |
| Repair part consumption | MOVE_TO_NAMED_OWNER | #22 `fleetone_repair`; Supplies remains explicitly non-RO. |

No parallel Product, Part, Employee, Unit, Stock ledger, Inventory Master, valuation or approval engine is created.

