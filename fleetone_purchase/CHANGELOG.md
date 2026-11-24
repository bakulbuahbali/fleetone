
## 19.0.2.0.1 — 2026-10-12 — Runtime Cleanliness R1

release version; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


# Changelog

## 19.0.2.0.0

- Rebuilt `fleetone_purchase` as standalone FleetOne addon #18 for Odoo 19 Community.
- Excluded every source file whose basename begins with `0`.
- Rejected commented tutorial HTTP/model scaffolding as business implementation while retaining active filenames as harmless compatibility stubs.
- Preserved and hardened historical ACL external ID `access_fleetone_purchase_fleetone_purchase`.
- Reused standard Odoo Purchase, Stock, Product SupplierInfo and Accounting navigation instead of creating parallel engines.
- Implemented FleetWise PO Issue semantics: issued PO immutable and inventory unchanged until receipt.
- Implemented partial/backorder Receive PO semantics with receipt-level quantity/cost and immutable Done evidence.
- Integrated FleetOne Inventory protected owner APIs for location weighted-average cost and immutable `purchase` transactions.
- Implemented FleetWise Automated PO / Quick Receipt selection from Inventory Master low-stock signals.
- Added dedicated Purchase roles, company rules and backend security guards.
- Added enterprise list/search/kanban/form, statusbar, action/smart/body/One2many buttons, pivot/graph analysis, settings and reports.
- Uses Odoo 19 `models.Constraint`; legacy `_sql_constraints` remaining: zero.
- Added Enterprise Development Guardrail, preservation/ownership/parity/UI matrices, tests and deterministic static validation.

- Preserved Odoo 19 one-step/two-step approval semantics without accidentally requiring FleetOne Manager during an allowed one-step confirmation.
- Hardened managed-PO boundary so generic Odoo Purchase users cannot enter FleetOne governance or edit FleetOne commercial content without the dedicated FleetOne role.
- Corrected receipt and Automated PO cost basis to Odoo 19 discounted supplier/PO unit price.
- Made FleetOne issued evidence/chatter idempotent across nested Odoo confirm/approve hooks.
