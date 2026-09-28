# FleetOne Tracker — Feature Preservation Matrix

| Original / handed-off capability | Decision | Corrected implementation |
|---|---|---|
| One Tracker Master per Unit | KEEP_AND_HARDEN | `fleetone.tracker.unit`, automatically synchronized from `fleet.vehicle`; manual create disabled |
| Current operational location snapshot | KEEP_AND_HARDEN | Tracker Master snapshot is protected; changed through Transfer Unit |
| Location master and customer/vendor/shop/yard semantics | KEEP_AND_HARDEN | `fleetone.tracker.location` with partner/address/billing flags |
| Tracker billing/rate rules | KEEP_AND_HARDEN | `fleetone.tracker.rate` with scope, rounding, duration, min/max and pure billing result API |
| Should-have-earned | KEEP_AND_HARDEN | computed/rated on `fleetone.tracker.history` and surfaced on Tracker Master/Vehicle |
| Location history | KEEP_AND_HARDEN | controlled open/close/cancel lifecycle, reverse chronological views |
| Transfer workflow concept | KEEP_AND_HARDEN | `fleetone.transfer.unit.wizard`, closes old history and creates new history atomically in one transaction |
| Transfer meter input | DEFER_WITH_CONTRACT | meter snapshot retained; authoritative history belongs to #12 `fleetone_meter` |
| `fleet.vehicle` tracker summary fields/methods | KEEP_AND_HARDEN | all 14 original fields and all 36 original methods retained |
| Tracker Unit Tool assignment fields/methods | MOVE_TO_NAMED_OWNER | `tool_assignment_ids`, `tool_assignment_count`, compute/action contracts handed to #30/#31 |
| `hr.employee` Tool extension | MOVE_TO_NAMED_OWNER | #30/#31; no executable Tool engine in addon #11 |
| `fleetone.tool.inventory` | MOVE_TO_NAMED_OWNER | #30 `fleetone_tool_inventory` |
| `fleetone.tool.kit` / `.line` | MOVE_TO_NAMED_OWNER | #31 `fleetone_tool` |
| Vehicle tracker device | MOVE_TO_NAMED_OWNER completed | reclaimed from #5 as `fleetone.vehicle.tracker.device` |
| Vehicle/device assignment history | MOVE_TO_NAMED_OWNER completed | reclaimed from #5 as `fleetone.vehicle.tracker.assignment` |
| Device event history | MOVE_TO_NAMED_OWNER completed | reclaimed as immutable `fleetone.vehicle.tracker.history` |
| Device IMEI/serial legacy SQL constraints | REWRITE_ODDO19_EQUIVALENT | two `models.Constraint` unique backstops |
| Commented scaffold controller/demo/model/view | REJECT_WITH_REASON | no executable business capability; excluded from production |

`ORIGINAL_ACTIVE_FEATURE_LOSS: NONE` means active capability is either implemented in its
correct owner here or preserved through an explicit named downstream owner. It does not claim
that #30/#31 are already implemented.

