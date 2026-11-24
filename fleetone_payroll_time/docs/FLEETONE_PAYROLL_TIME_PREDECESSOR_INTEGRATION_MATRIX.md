# FleetOne Payroll Time — Predecessor Integration Matrix

| Predecessor | Consumed contract | #28 behavior |
|---|---|---|
| Base / Security | FleetOne role/category/company foundation | Uses FleetOne company/security hierarchy |
| Vehicle | canonical `fleet.vehicle` / Unit ID | Optional payroll-line context + smart navigation |
| Driver | Driver/Employee identity, mechanic flag, RO billing context | Payroll/time/productivity dimensions; reclaims deferred Driver Time contract |
| License Cert | `fleetone.driver.training` dynamic time handoff | Creates/updates Draft Time Tracker through #28 owner token; never mutates frozen evidence |
| Tracker | Unit/location/duration summary + active payroll bridge | Exact bridge preserved; scoped payroll context smart button |
| Repair | canonical employee `fleetone.repair.labor` | Primary FleetWise RO-hour productivity numerator |
| Workshop | approved mechanic `fleetone.workshop.time.entry` | Reconciliation context only; not double-counted into Repair Hours |
| Assignment | `fleetone.driver.assignment` time range | Informational availability overlap |
| Trip | completed Trip actual start/end | Informational operating overlap |

Dependencies stop at addon #27. Traffic Violation #29 and later owners are never imported, referenced by executable XML/Python, or placed in the manifest.

