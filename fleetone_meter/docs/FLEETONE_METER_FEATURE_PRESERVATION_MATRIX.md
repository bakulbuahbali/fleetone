# FleetOne Meter — Feature Preservation Matrix

| Baseline contract | Decision | Final implementation |
|---|---|---|
| Active Tracker Meter bridge | KEEP_AND_HARDEN | Preserved fields/methods and original payload keys; now validates/creates authoritative Meter Reading |
| `fleetone.vehicle.meter` from Vehicle handoff | MOVE_TO_NAMED_OWNER | Restored in `fleetone_meter` with all handed-off fields/methods plus enterprise lifecycle/continuity |
| `fleetone.vehicle.meter.line` from Vehicle handoff | MOVE_TO_NAMED_OWNER | Restored with all handed-off fields/methods plus immutable evidence, validation, native Odoo trace |
| `fleetone.wiz.create.new.meter` | MOVE_TO_NAMED_OWNER | Restored as controlled replacement workflow |
| Legacy meter name uniqueness | KEEP_AND_HARDEN | Odoo 19 `models.Constraint`, unique per Unit |
| Legacy non-negative reading constraint | KEEP_AND_HARDEN | Odoo 19 `models.Constraint` plus backend validation |
| Physical reading after device replacement | KEEP_AND_HARDEN | Physical value remains device truth; continuity offset produces lifetime effective value |
| Old Meter close before replacement | KEEP_AND_HARDEN | Closing Posted reading occurs before old Meter is replaced; transaction is atomic |
| Copy recent readings option | MERGE_WITHOUT_LOSS | Copied rows are Void reference snapshots so they cannot contaminate authoritative progression |
| Carry PM schedules option | DEFER_WITH_CONTRACT | Intent/evidence retained; #20 `fleetone_pm` remains owner, no reverse dependency |
| FleetWise Recover recalculation intent | KEEP_AND_HARDEN | Recalculate wizard re-evaluates affected chain without rewriting physical evidence |
| Odoo native odometer coexistence | KEEP_AND_HARDEN | Distance postings create traceable `fleet.vehicle.odometer` evidence using lifetime value |
| Unit meter summary fields from Base/Vehicle | MERGE_WITHOUT_LOSS | Meter updates Base-owned summaries through Vehicle's controlled internal API |
| Tracker transfer meter snapshot | MERGE_WITHOUT_LOSS | Tracker remains transfer evidence; Meter becomes authoritative reading owner by policy |
| FleetOne Documents | KEEP_AND_HARDEN | Meter Master/Reading/Replacement links reuse #10 document subsystem |
| Unfinished Odoo scaffold files | KEEP | Valid no-op compatibility filenames retained where active baseline contained them |
| Later Fuel/Fluid/PM/Repair/Trip engines | DEFER_WITH_CONTRACT | Stable source names/hooks only; no executable dependency or implementation theft |
| Parallel `fleetone.vehicle.master` | REJECT_WITH_REASON | Canonical Unit Master remains `fleet.vehicle` |
| Core247 integration/dependency | REJECT_WITH_REASON | FleetOne is standalone |
| Files with basename beginning digit `0` | REJECT_WITH_REASON | User-designated backups/history excluded from baseline and package |

