## 19.0.2.2.0 — 2026-10-13

Batch03 berdasarkan export 20261013-012107; rincian ada pada README_BATCH03_ID.md.

# Changelog

## 19.0.2.1.2 — 2026-10-12 — Runtime Cleanliness R1

Odoo 19 normalized search operators; release validation metadata; release version; translated product related field; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.2.1.1
- Runtime-proven XML loader correction for `fleetone_inventory`.
- Removed leading BOM/blank prefixes before XML declarations across all active XML files.
- Normalized CSV prefixes and verified ACL import contract.
- Preserved FleetWise Part Code warranty days / distance / hours behavior.
- Windows Odoo upgrade remains pending runtime verification.


# Changelog

## 19.0.2.1.0
- Added Part warranty days/distance/hours and guidance fields.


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

