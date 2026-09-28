# FleetOne Tracker — Downstream Contract Matrix

| Later addon | Contract supplied by Tracker #11 | Boundary |
|---|---|---|
| #12 `fleetone_meter` | transfer `start_meter_value` / `end_meter_value` snapshots, vehicle/tracker-unit references | Meter addon owns authoritative meter/device/readings and progression |
| #16 `fleetone_transfer` | `transfer_reference`, source/target location, timestamps, close reason | Formal transfer documents may link to history; no reverse dependency |
| #26 `fleetone_assignment` | current tracker location and vehicle payload | Dispatch/driver assignment stays in Assignment |
| #30 `fleetone_tool_inventory` | named handoff of original `fleetone.tool.inventory` and HR/tool intent | Not executable in #11 |
| #31 `fleetone_tool` | named handoff of original Tool Kit/Kit Line and Tracker Unit tool links | Not executable in #11 |
| #32 `fleetone_contract` | rate/history payload and should-have-earned evidence | Actual contract price/revenue remains Contract/Accounting-owned |
| #36 `fleetone_reporting` | `_prepare_earnings_summary_payload()` and vehicle tracker payload | Reporting aggregates only; Tracker keeps transactional evidence |
| #37 `fleetone_dashboard` | read models/summary fields | No dashboard engine in #11 |
| #38 `fleetone_integration` | stable tracker/device/history model contracts | External GPS/API synchronization lives there |
| #39 `fleetone_mobile` | transfer/history/device read/action contracts | No mobile client implementation here |
| #40 `fleetone_ai_predictive` | clean historical location/device telemetry evidence | No predictive engine here |

