
# FleetOne Purchase — FleetWise V6 Parity Matrix

| FleetWise Purchase behavior | FleetOne / Odoo 19 adaptation | Status at source stage |
|---|---|---|
| Select vendor and inventory location | Qualified `fleetone.vendor` + FleetOne-enabled internal `stock.location` on standard PO | IMPLEMENTED |
| Transaction date/time and automatic user | Standard `date_order` + Odoo buyer/user | IMPLEMENTED |
| PO freight | `fleetone_freight_amount` in PO currency | IMPLEMENTED |
| Vendor tax rate used for parts | Vendor tax snapshot + standard Odoo line taxes/fiscal/accounting authority | IMPLEMENTED |
| Unlimited Parts | Standard Odoo `purchase.order.line` One2many + FleetOne Part bridge | IMPLEMENTED |
| Issue PO | `action_fleetone_issue_po` delegates to Odoo Purchase confirmation/approval and preserves native one-step/two-step policy | IMPLEMENTED |
| Issued PO cannot be changed | Backend immutability of supplier/routing/commercial/printable header content and lines | IMPLEMENTED |
| Issuing PO does not update inventory | Odoo incoming stock receipt is created but physical inventory changes only on Done receipt | IMPLEMENTED |
| Receive issued PO | Standard incoming `stock.picking` generated from the PO | IMPLEMENTED |
| Receipt freight may replace PO freight | Separate authoritative receipt freight evidence; issued PO remains immutable | IMPLEMENTED |
| Record receipt managers/approvers | Receipt approver users + optional company policy requiring manager evidence | IMPLEMENTED |
| Change quantity received | Odoo receipt move actual quantity / backorder workflow | IMPLEMENTED |
| Change receipt part cost | `fleetone_received_unit_cost` before Done; captured in company currency | IMPLEMENTED |
| Partial receipt/backorder | Only Done move quantity updates evidence; remaining Odoo backorder keeps PO Issued/Partial | IMPLEMENTED |
| Cancel remaining backorder | Manager Close Remaining captures short-close quantity and reason without rewriting issued order quantity | IMPLEMENTED |
| Posted receipt immutable | Backend receipt/cost/evidence locks after Done | IMPLEMENTED |
| Receipt updates quantity and part cost | Odoo Stock updates physical quantity; discounted PO unit price seeds receipt cost; Inventory protected API updates location operational WAC + immutable transaction | IMPLEMENTED |
| PO closes when no remaining quantity | Computed FleetOne lifecycle Closed when received/manager-closed balance reaches zero | IMPLEMENTED |
| Automated PO from low stock | Inventory Master low-stock signals + selectable location/vendor/Parts | IMPLEMENTED |
| Create Purchase Order | Automated PO wizard creates draft managed standard Odoo PO | IMPLEMENTED |
| Create Quick Receipt | Wizard reuses Inventory #13 Quick Receive | IMPLEMENTED |
| Preview low-stock report | Preview action + QWeb Low Stock Review | IMPLEMENTED |

Odoo financial stock valuation/accounting remains authoritative. FleetOne location average cost is operational FleetWise evidence and does not post a parallel journal.

