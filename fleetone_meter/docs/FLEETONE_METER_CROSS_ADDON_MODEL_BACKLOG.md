# FleetOne Meter — Cross-Addon Model Backlog

This backlog records intentionally deferred work. It is not permission for addon #12 to implement later domains.

| Owner addon | Deferred contract | Reason |
|---|---|---|
| `fleetone_fluid` #14 | create/recover Meter readings from Fluid Ticket posting/out-of-sequence recovery | Fluid Ticket lifecycle is not owned by Meter |
| `fleetone_fuel` #15 | create Meter readings and consumption diagnostics from Fuel transactions | Fuel transaction engine belongs to #15 |
| `fleetone_pm` #20 | recalculate next-due schedules after meter replacement; act on `carry_pm_schedules_requested` | PM schedule engine belongs to #20 |
| `fleetone_repair` #22 | capture repair/work-order meter readings | Repair workflow belongs to #22 |
| `fleetone_trip` #27 | trip start/end meter evidence | Trip lifecycle belongs to #27 |
| `fleetone_alerts` #35 | alerts from Meter validation/anomaly state | alert orchestration belongs to #35 |
| `fleetone_reporting` #36 | enterprise cross-domain Meter analytics | reporting aggregation belongs to #36 |
| `fleetone_integration` #38 | telematics/import connectors and idempotency adapters | integration connectors belong to #38 |

No predecessor source should be patched from this addon to implement these deferred domains.

