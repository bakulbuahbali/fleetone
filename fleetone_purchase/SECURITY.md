
# FleetOne Purchase Security

FleetOne Purchase never relies on button visibility for authorization.

## Roles

- **Purchase Viewer** — read Purchase/Receipt/vendor-price/evidence surfaces; inherits Inventory Viewer.
- **Purchase User** — prepares FleetOne POs and receives PO stock through controlled actions; inherits Inventory User and Odoo Purchase User.
- **Purchase Auditor** — read-only purchasing and immutable receipt/ledger evidence; inherits Inventory Auditor.
- **Purchase Manager** — approval, close-remaining authority, supplier metadata maintenance and draft/cancel document deletion; inherits Purchase User, Purchase Auditor, Inventory Manager and Odoo Purchase Manager.

A generic Inventory User does not automatically receive FleetOne Purchase rights.

## Backend protections

Managed Purchase Orders can be incomplete while Draft, but relationships remain company-coherent. Entry into FleetOne governance and edits to FleetOne commercial fields require the dedicated FleetOne Purchase User role even when a user already has generic Odoo Purchase permissions. Full vendor/location/Part readiness is required at Check/Issue/Approve. Issued PO supplier, routing, dates, buyer, Incoterm, origin, printed notes, internal purchase note, freight, tax/commercial context and lines are immutable. Issued/approval managed POs cannot be deleted. Remaining quantities are never silently rewritten; a manager-only close workflow records short-close quantity, user, timestamp and reason.

Receipt destination, Part/product consistency, receipt approver policy, before-cost snapshots and final ledger evidence are backend-validated. A Done receipt cannot have its FleetOne receipt freight, approval or cost evidence changed through ordinary writes.

FleetOne metadata on `product.supplierinfo` is manager-maintained even if standard Odoo supplier-info ACLs are broader. Odoo's standard vendor-price fields remain authoritative.

## Multi-company

Purchase Order, Purchase Order Line, Stock Picking and Stock Move rules restrict FleetOne Purchase roles to allowed companies. Model methods also validate company coherence for vendor, Part, location, Unit and receipt approvers.

