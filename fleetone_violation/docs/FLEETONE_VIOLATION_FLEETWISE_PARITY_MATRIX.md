# FleetOne Violation — FleetWise V6 Parity Matrix

FleetWise V6 page 34 defines the Violation Code Form used by Employee Traffic Violations, with examples such as **SPEEDING** and **RECKLESS DRIVING**. Page 39 defines unlimited traffic-violation events per employee, with violation date, employee, optional vehicle, and unlimited details inside one event.

| FleetWise target | FleetOne #29 adaptation | Status |
|---|---|---|
| Violation Code master | `fleetone.violation.code` | IMPLEMENTED |
| Example codes | SPEEDING / RECKLESS-DRIVING seed rows | IMPLEMENTED |
| Unlimited events per employee | `fleetone.driver.violation` linked to canonical Driver | IMPLEMENTED |
| Date + employee + optional vehicle | required date/Driver + optional canonical Unit | IMPLEMENTED |
| Unlimited detail violations/event | `fleetone.driver.violation.line` One2many | IMPLEMENTED |
| Browse/search/report | Odoo 19 Search/List/Form + QWeb | ODOO ADAPTATION |
| Points/severity | explicit FleetOne enterprise extension | EXTENSION |
| Review/appeal/settlement | source-design enterprise extension | EXTENSION |
| Trip/Assignment/Tracker provenance | predecessor evidence | OWNER-SAFE EXTENSION |
| Payroll reference | evidence only, no payroll posting | OWNER-SAFE EXTENSION |

FleetOne preserves the business interaction contract rather than copying VB desktop storage/key/pixel mechanics.
