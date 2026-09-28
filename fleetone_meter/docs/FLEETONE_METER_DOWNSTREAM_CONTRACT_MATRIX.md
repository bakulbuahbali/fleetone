# FleetOne Meter — Downstream Contract Matrix

This file documents stable extension points for later addons without creating reverse dependencies.

| Later owner | Expected Meter contract | Meter implementation now |
|---|---|---|
| `fleetone_inventory` #13 | may read Meter/Unit summary for operational context | read-only model relations/actions; no Inventory import |
| `fleetone_fluid` #14 | may submit meter reading from fluid transaction | `fleetone.vehicle.meter.create_reading_from_source(...)`; source value `fluid` reserved |
| `fleetone_fuel` #15 | may submit meter reading from fuel transaction | same public service; source value `fuel` reserved |
| `fleetone_transfer` #16 | may supply Unit meter snapshot during transfer | Tracker transfer bridge already consumes predecessor snapshot; no #16 dependency |
| `fleetone_pm` #20 | consumes lifetime readings and replacement continuity; may act on carry-forward request | `current_effective_value`, Reading effective values, replacement `carry_pm_schedules_requested` |
| `fleetone_repair` #22 | may submit work-order meter readings | public reading service; source value `repair` reserved |
| `fleetone_assignment` #26 | may read latest Meter status | stable Meter/Unit summary fields |
| `fleetone_trip` #27 | may submit trip start/end meter readings | public reading service; source value `trip` reserved |
| `fleetone_reporting` #36 | reads immutable meter/replacement facts | owned persistent models and Meter History report |
| `fleetone_alerts` #35 | may inspect validation/anomaly counts | `validation_state`, `anomaly_count` |
| `fleetone_integration` #38 | may ingest external readings through bounded owner API | public reading service, no integration engine here |
| `fleetone_mobile` #39 | may call normal secured Meter operations | backend role checks remain authoritative |
| `fleetone_ai_predictive` #40 | may consume lifetime deltas/history | immutable posted reading chain and replacement continuity |

## Public service rule

Later addons must call Meter-owned services rather than writing Posted evidence or Meter lifecycle fields directly. They may extend the `source` selection through normal Odoo extension patterns if additional source identities are required.

