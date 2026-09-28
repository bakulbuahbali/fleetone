
# FleetOne Purchase — Model Ownership

| Contract | Decision | Owner / treatment |
|---|---|---|
| `purchase.order` | REUSE_AND_EXTEND | Odoo Purchase is canonical PO/RFQ/approval/commercial-total authority; FleetOne adds FleetWise issue/location/evidence semantics. |
| `purchase.order.line` | REUSE_AND_EXTEND | Odoo line quantity/price/tax authority; FleetOne adds Part and short-close evidence. |
| `stock.picking` | REUSE_AND_EXTEND | Odoo Stock is canonical receipt/backorder/physical transfer authority; FleetOne adds Receive PO evidence. |
| `stock.move` | REUSE_AND_EXTEND | Odoo physical move quantity is authoritative; FleetOne captures receipt unit-cost and before/after cost evidence. |
| `product.supplierinfo` | REUSE_AND_EXTEND | Odoo vendor-price/minimum-qty/lead-time authority; FleetOne adds Vendor/Part/warranty/return metadata. |
| `fleetone.part` | REUSE | Inventory #13 remains FleetOne Part profile over Odoo Product. |
| `fleetone.inventory.master` | REUSE | Inventory #13 owns location stocking policy, low/high levels and operational weighted-average cost. |
| `fleetone.inventory.transaction` | REUSE | Inventory #13 owns immutable business evidence and reserves `transaction_type='purchase'` for this addon. |
| `fleetone.inventory.quick.receive` | REUSE | Automated PO may create predecessor Quick Receive exactly as FleetWise permits. |
| `fleetone.inventory.return` | REUSE | Purchase smart-navigation opens predecessor Vendor Returns; return engine remains Inventory-owned. |
| `fleetone.vendor` / history | REUSE | Vendor #3 owns supplier identity/commercial defaults/history; Purchase logs purchase/receipt events. |
| `fleet.vehicle` | REUSE | Canonical Unit remains Odoo Fleet/FleetOne predecessor; optional PO context only. |
| Vendor Bill (`account.move`) | REUSE | Odoo Accounting remains invoice/posting authority; PO uses standard Vendor Bills navigation. |
| `stock.quant` | REUSE_NOT_MUTATE | Odoo physical quantity authority; Purchase never directly mutates it. |
| Later Repair/PM/Tire/Tool/Fluid purchase context | DEFER_WITH_CONTRACT | Later owners #19+ may extend standard PO lines/links; Purchase does not hard-depend on them. |
| Parallel `fleetone.purchase.order` | REJECT | Would duplicate Odoo Purchase and create synchronization/security defects. |

