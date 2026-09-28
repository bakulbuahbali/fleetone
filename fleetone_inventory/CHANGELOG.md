# Changelog

## 19.0.2.0.0

- Rebuilt placeholder Inventory scaffold as an enterprise Odoo 19 addon.
- Preserved active Inventory business intent while excluding digit-0 backup files.
- Reconciled FleetWise Inventory Master, Bin/Shelf, Adjustment, Quick Receive, Return and Inventory Transaction behavior.
- Kept Odoo Stock as physical stock/valuation authority.
- Added FleetWise location-level weighted average cost and before/after cost evidence.
- Added primary/alternate Parts Supplier handling.
- Added controlled backend lifecycle/evidence tokens that cannot be spoofed through JSON/RPC context values.
- Reused Component-owned `stock.move.fleetone_vehicle_id` and exposed legacy `fleet_vehicle_id` as a compatibility alias instead of redefining the field owner.
- Deferred Transfer, Supplies and Purchase/Automated-PO execution to addons #16, #17 and #18.
- Replaced legacy constraint patterns with Odoo 19 `models.Constraint` declarations where database backstops are appropriate.
- Added enterprise security, views, reports, cron, documentation, static validator and tagged test source.

