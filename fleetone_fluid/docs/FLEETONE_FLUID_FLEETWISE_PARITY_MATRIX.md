
# FleetOne Fluid — FleetWise V6 Parity Matrix

| FleetWise V6 behavior | FleetOne #14 implementation | Status |
|---|---|---|
| Fluid Ticket Entry | Draft ticket, Unit/Fluid/UoM/qty, Meter snapshot, validation | IMPLEMENTED |
| Tag/UnTag entry rows | `tagged` + Tag/UnTag actions | IMPLEMENTED |
| Post Tagged Tickets | batch wizard posts tagged Draft/Validated tickets in chronological order | IMPLEMENTED |
| Posted Fluid Ticket reporting/history | canonical Posted/Voided ticket history with dedicated browse action | IMPLEMENTED/HARDENED |
| Recover out-of-sequence tickets | sequential recomputation of previous ticket, meter delta, consumption/100 and cost/meter unit + immutable recovery run | IMPLEMENTED/HARDENED |
| Type Fluid defaults | Fluid Type defaults for UoM, Part, mode, Cost Code, meter/quantity/consumption policy | IMPLEMENTED for non-fuel fluids |
| Meter integration | authoritative #12 Meter service, source=`fluid` | IMPLEMENTED |
| Inventory consumption | physical Odoo Stock issue + #13 ledger evidence | IMPLEMENTED |
| Correction of posted error | controlled manager Void/Reverse rather than unrestricted historical editing | HARDENED ODOO ADAPTATION |
| Tank/Pump/Fuel interface | named owner `fleetone_fuel` #15 | DEFERRED BY PUBLISHED OWNERSHIP |
| Update Tank WAC for purchased fuel | #15 Fuel + #13 Inventory authority | DEFERRED BY PUBLISHED OWNERSHIP |
| MPG/GPH fuel analysis | #15 Fuel | DEFERRED BY PUBLISHED OWNERSHIP |

FleetWise V6 is a functional blueprint, not a requirement to reproduce its old database-key or unrestricted posted-edit design. FleetOne uses relational Odoo evidence, explicit lifecycles and backend authorization.

