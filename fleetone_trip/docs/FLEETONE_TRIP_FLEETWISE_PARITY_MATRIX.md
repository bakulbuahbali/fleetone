



# FleetOne Trip — FleetWise V6 Parity Matrix

FleetWise V6 does **not** document a dedicated Trip module. Its direct functional
reference for addon #27 is the **Pre Trip Inspection Form**. FleetWise says the
operator selects Unit and Employee, may enter Odometer or Hour Meter, records
pass/fail and a short comment, then posts inspections so they remain as history.
FleetOne adapts that behavior without bypassing canonical predecessor owners.

| FleetWise target | FleetOne Trip adaptation | Status |
|---|---|---|
| Choose Unit | `fleetone.trip.vehicle_id` / related inspection Unit | IMPLEMENTED |
| Choose Employee | canonical Driver + related HR Employee | IMPLEMENTED |
| Odometer / Hour Meter | inspection + trip start/end snapshots | IMPLEMENTED |
| Passed / Failed | checklist results + aggregate `passed` | IMPLEMENTED |
| Short comment | inspection and checklist comments | IMPLEMENTED |
| Post inspection to history | Draft → Posted immutable inspection lifecycle | IMPLEMENTED |
| Failed finding follow-up | owner-safe optional canonical Tickler | ENTERPRISE EXTENSION |
| Update Unit Meter | Trip does not bypass Meter owner; canonical Meter records remain separate | OWNER-SAFE ODOO ADAPTATION |
| Route/stops/dispatch/KPI | Current FleetOne Trip structure, not stated as FleetWise parity | FLEETONE ENTERPRISE EXTENSION |




