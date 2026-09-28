
# FleetOne Tire — FleetWise Version 6 Parity

| FleetWise contract | FleetOne implementation | Source status |
|---|---|---|
| Tire Definition identifies type, size and steer/drive purpose | `fleetone.tire.definition` with size, application, load/speed/ply and default life/tread policy | IMPLEMENTED |
| Tire Manufacturer identifies manufacturer for life comparison | `fleetone.tire.manufacturer` | IMPLEMENTED |
| Tire Location identifies wheel position or spare/inventory; mounted flag controls mileage | `fleetone.tire.location` with mounted flag, axle, side, wheel position, inventory/spare/repair context | IMPLEMENTED |
| Unique Tire ID up to 15 characters | `fleetone.tire.tire_id`, normalized uppercase, max 15, unique per company | IMPLEMENTED |
| Tire can be mounted on Unit | controlled Tire movement workflow; `fleet.vehicle` remains sole Unit authority | IMPLEMENTED |
| Only mounted Tires collect mileage | Tire checkpoint only for state `mounted` + mounted Tire Location | IMPLEMENTED |
| Actual Miles updated from Fluid/Fuel Tickets | FleetOne Fuel posts authoritative Meter readings; Tire hooks posted Meter evidence and lifetime continuity | IMPLEMENTED IN CURRENT ARCHITECTURE |
| Purchase date and cost | Tire purchase evidence + received `purchase.order.line` bridge | IMPLEMENTED |
| Anticipated vs Actual Miles estimate remaining life | anticipated/actual/remaining/life-percent metrics | IMPLEMENTED |
| Tread depth estimates remaining life | original/current/minimum tread and remaining-life estimate | IMPLEMENTED |
| Tire Flat selects Tire; Unit/Location derived; Vendor and cost update Tire history | Draft→Posted `fleetone.tire.flat` snapshots Unit/Location and rolls posted cost into lifecycle totals | IMPLEMENTED |
| Tire Retread selects Tire, Vendor and cost and updates Tire history | Draft→Posted `fleetone.tire.retread`, cost history plus optional renewed tread/expected distance | IMPLEMENTED |
| Comparable life/cost analysis | list/search/pivot/graph event analysis, Tire lifecycle cost and cost/distance | IMPLEMENTED |

| Tire lifecycle analysis | Tire-level Pivot/Graph by manufacturer/definition/state plus Flat/Retread/Inspection analytics, leaving cross-module reporting to later `fleetone_reporting` | IMPLEMENTED IN ADDON SCOPE |

