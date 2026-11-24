# Changelog

## 19.0.2.1.2 — 2026-10-12 — Runtime Cleanliness R1

release validation metadata; release version; translated index; unique field labels; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.2.1.1
- Runtime-proven Odoo 19 XML loader correction for `fleetone_fuel`.
- Removed BOM/blank prefixes before XML declarations across every active Fuel XML file, including `security/fuel_security.xml`.
- Normalized CSV prefix/header loading and revalidated the complete ACL contract.
- Re-audited Python AST, XML parsing, manifest assets and dependency direction for addon #15.
- Preserved Fuel Ticket Draft/Validated/Posted/Voided evidence, Fuel Type, Tank, Pump,
  Post Tagged, Recalculate, Pump Interface CSV import, Recovery, Update Tank/WAC,
  Inventory/Stock integration, Meter posting, MPG/GPH bounds, capacity checks,
  cost-per-meter and vehicle fuel history.
- Windows Odoo runtime upgrade remains pending until this exact package is tested.


# Changelog

## 19.0.2.1.0
- Fuel efficiency validation now follows Unit -> Vehicle Model -> Fuel Type -> System Control precedence.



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
