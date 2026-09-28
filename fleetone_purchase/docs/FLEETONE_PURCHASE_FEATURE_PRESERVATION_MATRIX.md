
# FleetOne Purchase — Feature Preservation Matrix

| Original active intent / artifact | Decision | Corrected result |
|---|---|---|
| Active tutorial manifest | REWRITE_WITHOUT_BUSINESS_LOSS | Real Odoo 19 manifest with only verified direct dependencies and enterprise load order. |
| Commented tutorial controller/templates/model/demo | REJECT_WITH_REASON | No executable business capability; active filenames retained as harmless compatibility stubs where useful; no public route added. |
| Historical ACL external ID | KEEP_AND_HARDEN | `access_fleetone_purchase_fleetone_purchase` now targets standard `purchase.order`, dedicated Purchase User, no unlink. |
| PO/Receipt/Bill awareness from original folder plan | KEEP_AND_HARDEN | Standard Odoo Purchase/Stock/Accounting authority with FleetOne FleetWise context and smart navigation. |
| FleetOne Part purchasing | KEEP_AND_HARDEN | PO line links `fleetone.part` to canonical Odoo Product/UoM. |
| Fleet location purchasing | KEEP_AND_HARDEN | FleetOne-enabled internal receipt location controls Odoo incoming route/destination. |
| Vendor price matrix + SLA/warranty/return | MERGE_WITHOUT_LOSS | Standard `product.supplierinfo` price/lead-time plus FleetOne Vendor/Part/warranty/return metadata. |
| Low stock rules / draft PO generation | MERGE_WITHOUT_LOSS | Inventory Master owns low-stock calculation; Purchase owns Automated PO selection/PO creation. |
| Quick Receive option | REUSE_PREDECESSOR | Automated PO can create Inventory #13 Quick Receive; no duplicate receiving engine. |
| Receive PO / partial backorder | ADD_TO_COMPLETE_FLEETWISE | Standard Odoo receipt/backorder plus FleetOne actual receipt cost and evidence. |
| Return to Vendor | REUSE_PREDECESSOR | Inventory #13 Vendor Return remains owner; Purchase provides navigation. |
| Vendor Bill | REUSE_ODOO | Standard Odoo Vendor Bills remain authoritative; no accounting posting engine here. |
| Later Repair/PM/Tire/Tool/Fluid linkage | DEFER_WITH_CONTRACT | No dependency on addons #19+; later owners extend standard PO contracts. |
| Legacy `_sql_constraints` | REWRITE | Odoo 19 `models.Constraint`; zero legacy blocks in corrected source. |

`ORIGINAL_ACTIVE_FEATURE_LOSS: NONE` is a source-preservation conclusion; it is not a runtime claim.

