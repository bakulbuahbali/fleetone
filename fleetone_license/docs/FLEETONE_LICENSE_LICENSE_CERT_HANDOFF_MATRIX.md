# FleetOne License — Addon #8 → #9 Handoff Matrix

## Shared License Type

`fleetone.license.type` was moved early to `fleetone_license_cert` #8 because
Driver License required it before #9 existed.

The old #9 contract preserved in #8 is:

- 38 fields;
- 24 methods;
- 5 Odoo 19 `models.Constraint` declarations;
- the same model identity `fleetone.license.type`.

Addon #9 therefore uses `_inherit = "fleetone.license.type"` only. It never
declares a second `_name = "fleetone.license.type"` master.

## Vehicle-domain handoff reclaimed here

| Handoff from #8 | Contract | #9 result |
|---|---:|---|
| `fleetone.vehicle.license` | 26 fields / 19 methods / 1 constraint intent | Reclaimed as delegated Vehicle License specialization |
| `fleetone.permit` | 31 fields / 20 methods / 1 constraint intent | Reclaimed as delegated Permit specialization |
| `fleet.vehicle` licensing extension | 18 fields / 10 methods | Reclaimed and merged with original #9 Vehicle extension |

Machine-readable evidence is in `scripts/license_cert_handoff_contract.json`.

## Employee overlap

The old #9 `fleetone.employee.license` cannot run as a second employee
compliance engine because #8 already owns Driver License, Certification,
Medical and Training. The identity is retained as a read-only SQL compatibility
register and routes users to canonical #8 source records.

