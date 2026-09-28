
# FleetOne Vendor — FleetWise Version 6 Parity Matrix

| FleetWise V6 target | FleetOne Vendor implementation | Source status |
|---|---|---|
| Common browse/search behavior (pp. 9–16) | Enterprise Odoo list/form/search views, code/name/address/contact filters, archived/current/state filters and business group-bys | IMPLEMENTED IN ODOO STYLE |
| Price Level (p. 28) | Real `fleetone.vendor.price.level` with labor rate, parts markup, effective dates and vendor linkage | IMPLEMENTED |
| Terms (p. 31) | Real `fleetone.vendor.terms` with due-day semantics and optional Odoo payment-term bridge | IMPLEMENTED |
| Tax Code (p. 30) | Vendor parts/labor rate reference plus Base/Odoo tax bridges | IMPLEMENTED |
| Vendor Code Form (pp. 32–33) | Vendor profile backed by `res.partner`; vendor code, address/contact, commercial references, capabilities, rates, notes, contracts and coverage | IMPLEMENTED / HARDENED |
| Vendor used for vehicle acquisition | Stable `fleetone.vendor` supplier profile and downstream contract for later Vehicle owner | FOUNDATION IMPLEMENTED |
| Vendor used by Inventory/Purchase | Odoo purchase/receipt smart navigation plus stable Vendor/partner contract; transaction engine remains later owner | FOUNDATION IMPLEMENTED |
| Outside repair vendor | Explicit capability flag, contract/SLA, service-rating and history structures; Repair transaction remains later owner | FOUNDATION IMPLEMENTED |
| Vendor History (p. 74) | Vendor maintenance/service timeline model plus **all/part ZIP prefix locator** | IMPLEMENTED |
| Labor/Vendor repair-cost role (Repair Order section) | Vendor rate/contract/reference foundations preserved without implementing Repair Order in addon #3 | DEFERRED TO REPAIR OWNER BY CONTRACT |
| Professional navigation | FleetOne ▸ Vendors directory, contracts, ratings, ZIP coverage, history, ZIP locator, commercial masters | IMPLEMENTED |

FleetWise transaction flows that belong to later FleetOne addons are not
pulled forward into Vendor.  Addon #3 supplies the stable vendor-domain
contracts they require.

