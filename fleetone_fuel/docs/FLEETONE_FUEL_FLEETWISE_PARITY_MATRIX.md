


# FleetOne Fuel — FleetWise V6 Parity Matrix

| FleetWise V6 concept | FleetOne #15 implementation | Status |
|---|---|---|
| Fluid/Fuel Ticket Entry | Fuel Ticket Draft/Validated/Posted lifecycle | IMPLEMENTED/HARDENED |
| Tag/UnTag tickets | `tagged` + Tag/UnTag actions | IMPLEMENTED |
| Post Fluid Tickets | Post Tagged wizard, chronological processing | IMPLEMENTED |
| Posted Fluid Ticket history | canonical Posted/Voided Fuel Ticket history | IMPLEMENTED/HARDENED |
| Fuel Pump Interface | UTF-8 CSV import creates Draft Fuel Tickets | IMPLEMENTED/HARDENED |
| Pump Code | `fleetone.fuel.pump` linked to Tank | IMPLEMENTED |
| Tank Code | `fleetone.fuel.tank`, Odoo Stock-backed on-hand | IMPLEMENTED/HARDENED |
| Update Tank | real incoming Stock receipt + WAC | IMPLEMENTED/HARDENED |
| Type Fluid Code for fuel | `fleetone.fuel.type` fuel policy/efficiency bounds | IMPLEMENTED |
| Recalculate tickets | controlled MPG/GPH/meter-delta recompute | IMPLEMENTED |
| Recover Fluid Tickets utility | scoped recovery + immutable Recovery Run | IMPLEMENTED/HARDENED |
| Historical direct edit of posted tickets | replaced by controlled Void/Reverse/Recovery evidence | HARDENED ODOO ADAPTATION |

FleetWise is the functional blueprint; Odoo Stock, relational evidence, explicit workflows and backend authorization replace legacy parallel stock/edit behavior where appropriate.
