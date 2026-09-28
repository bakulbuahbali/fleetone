
# FleetOne Fluid — Downstream Contract Matrix

Later addons consume Fluid in the forward dependency direction; Fluid never imports them.

| Later addon | Stable Fluid contract |
|---|---|
| `fleetone_fuel` #15 | owns tank/pump/MPG/GPH conventional-fuel engine; must not create a competing non-fuel Fluid Ticket owner |
| `fleetone_transfer` #16 | may inspect inventory/stock evidence; no Fluid reverse dependency |
| `fleetone_purchase` #18 | may replenish Part inventory; Fluid consumption continues through canonical Ticket |
| `fleetone_pm` #20 | may consume posted Fluid and Meter evidence for service scheduling; no PM execution here |
| `fleetone_repair` #22 | may originate/link fluid consumption from a Repair Order through a later extension, while Fluid remains ticket owner |
| `fleetone_maintenance_history` #24 | reads posted/voided immutable operational evidence |
| `fleetone_trip` #27 | may correlate consumption to Trip/Unit/Meter history |
| `fleetone_alerts` #35 | may consume validation_state, waiting states and threshold evidence |
| `fleetone_reporting` #36 | reads Fluid Type/Ticket/Recovery facts and cost/meter analytics |
| `fleetone_dashboard` #37 | consumes reporting/KPI surface |
| `fleetone_integration` #38 | external ingestion should call normal secured Fluid/Fuel owner operations; no direct evidence writes |
| `fleetone_mobile` #39 | calls normal secured Fluid actions; backend authorization remains authoritative |
| `fleetone_ai_predictive` #40 | consumes posted history/consumption analytics; no writes to historical evidence |

Public owner contract from Meter that Fluid consumes: `fleetone.vehicle.meter.create_reading_from_source(...)` with `source='fluid'`. Inventory history is appended only through the predecessor's protected owner API.

