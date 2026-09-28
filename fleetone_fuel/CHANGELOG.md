
# FleetOne Fuel Changelog

## 19.0.2.0.0 — 2026-08-18

- Replaced unfinished Odoo scaffold with the named-owner Fuel domain.
- Added Fuel Type, Tank, Pump, Fuel Ticket, Tank Receipt/Update Tank, Pump Import Batch/Line and Recovery Run.
- Added controlled Fuel Ticket validation/posting/void flows, tagged batch posting and recalculation/recovery.
- Added Odoo Stock + FleetOne Inventory integration, Update Tank WAC and immutable inventory evidence.
- Added `fleetone_meter` source=`fuel` evidence and MPG/GPH-style analytics.
- Added Fuel Pump Interface CSV import to Draft tickets.
- Added enterprise security, List/Form/Search UI, statusbars, action/smart/body/One2many buttons, analysis and QWeb report.
- Added documentation, tagged source tests and deterministic source/static validator.
- Legacy `_sql_constraints` production declarations: zero.

