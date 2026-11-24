# FleetOne Payroll Time — FleetWise Version 6 Parity

| FleetWise target | FleetOne #28 implementation | Status |
|---|---|---|
| Payroll Time stores employee payroll time, commonly mechanics | Payroll Period + per-Driver payroll lines; HR Employee linked through canonical Driver | IMPLEMENTED |
| Mechanic payroll time is normally greater than repair-order time | Payroll versus canonical Repair Labor shown side-by-side | IMPLEMENTED |
| Reports compare payroll time with time billed on Repair Orders | Productivity snapshot/report: RO Repair Hours / Payroll Hours | IMPLEMENTED |
| Comparison is a measure of mechanic productivity | `productivity_percent` and weighted period average | IMPLEMENTED |
| Time Tracker records training, vacation, sick, etc. | Reclaimed `fleetone.driver.time` with those categories plus administration/other | IMPLEMENTED |
| Time Tracker captures non-Repair-Order time | Approved non-repair hours are tracked separately from Repair Labor | IMPLEMENTED |
| Reports explain payroll + non-repair versus repair time | Coverage and unaccounted-hours metrics expose reconciliation gaps | IMPLEMENTED / HARDENED |
| Employee-oriented entry and browsing | Driver/Employee smart navigation, search/grouping/calendar/analytics | IMPLEMENTED |
| Modern audit/locking | Validated/Closed workflow, sign-off, immutable snapshot/event evidence | ENTERPRISE ENHANCEMENT |
| Workshop/Trip/Assignment context | Informational reconciliation only; never double-counted as Repair Hours | OWNER-SAFE ENHANCEMENT |

FleetOne adapts FleetWise business intent to Odoo-native security, company scoping, chatter, record rules, analytics, and report actions rather than copying the legacy desktop screen pixel-for-pixel.

