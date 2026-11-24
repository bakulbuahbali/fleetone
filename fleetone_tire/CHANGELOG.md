## 19.0.2.0.1 — 2026-10-12 — Runtime Cleanliness R1

release validation metadata; release version; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


# Changelog

## 19.0.2.0.0

- Rebuilt `fleetone_tire` as FleetOne addon #19 from the active source baseline, excluding every basename beginning with `0`.
- Replaced the tutorial scaffold with FleetWise Tire Inventory, Flat and Retread functionality while preserving active compatibility file/XML-ID contracts.
- Added Tire Definition, Manufacturer, Location, serialized Tire, immutable Movement, Flat/Repair, Retread and Inspection models.
- Added controlled Mount/Dismount/Rotate/Transfer/Scrap and bulk Unit inspection.
- Integrated Tire mileage with FleetOne Meter lifetime continuity and therefore posted Fuel Ticket meter evidence.
- Integrated received FleetOne Purchase lines with serialized Tire creation without re-receiving or directly mutating Odoo Stock.
- Added Part, Unit, Vendor, Purchase and Fuel navigation.
- Hardened FleetWise 15-character Tire ID generation against the longer inherited Base sequence format without truncating sequence identity.
- Added deferred database uniqueness for mounted Unit + Tire Location slots while preserving atomic rotation.
- Hardened standard Duplicate so lifecycle, placement, mileage, purchase and history evidence are never cloned.
- Purchase serialization now prefers actual posted FleetOne receipt unit cost in company currency and is protected by a private serialization capability token.
- Flat and Retread posting append FleetOne Vendor History service evidence.
- Added Tire-level Pivot/Graph Lifecycle Analysis in addition to event analytics.
- Added Tire lifecycle card and barcode label reports.
- Added dedicated Tire security roles, multi-company rules, private workflow capability tokens and immutable posted evidence.
- Used Odoo 19 `models.Constraint`; no legacy `_sql_constraints` remain.
- Added Enterprise Development Guardrail, UI/UX and completeness matrices, deterministic source validator and post-install test source.

