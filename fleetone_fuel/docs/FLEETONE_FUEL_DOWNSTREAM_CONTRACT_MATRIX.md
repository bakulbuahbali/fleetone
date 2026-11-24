


# FleetOne Fuel — Downstream Contract Matrix

| Future addon | Stable Fuel evidence to consume | Rule |
|---|---|---|
| #16 Transfer | Tank stock locations/Inventory authority; no Fuel reverse dependency | Transfer owns inter-location transfer workflow |
| #18 Purchase | Tank + Fuel Type + Vendor + Update Tank receipt intent | Purchase may create PO/receipt bridge; Fuel does not depend on Purchase |
| #20 PM / #22 Repair | Posted Fuel/Meter anomalies may inform maintenance | no maintenance engine in Fuel |
| #27 Trip | Posted Fuel Ticket per Unit/date can be linked analytically | Trip remains owner of routes/journeys |
| #35 Alerts | `anomaly`, validation state, tank level status | Alerts owns notification orchestration |
| #36 Reporting | Fuel Ticket, Tank Receipt, Tank and Import evidence | Reporting owns cross-module reporting |
| #38 Integration | Pump codes/import batch contract | Integration owns external APIs/webhooks/provider transport |
| #39 Mobile | controlled create/submit APIs to be designed later | no public mobile controller here |
| #40 AI | posted efficiency/anomaly history | AI remains final consumer |
