# FleetOne Tracker — UI/UX Matrix

| Model / surface | Form | List | Search | Status / key actions | Smart / One2many UX |
|---|---|---|---|---|---|
| `fleetone.tracker.unit` | Yes | Yes | Yes | statusbar; Activate/Hold/Retire/Reset; Transfer Unit | Vehicle + History smart buttons; history One2many Open row |
| `fleetone.tracker.location` | Yes | Yes | Yes | Set Default | Current Units, History, Partner smart actions |
| `fleetone.tracker.rate` | Yes | Yes | Yes | Set Default; billing/rule structure | rate/history navigation |
| `fleetone.tracker.history` | Yes | Yes | Yes | statusbar; Close/Recalculate/Reopen/Cancel | Tracker Unit + Rate smart actions |
| `fleetone.vehicle.tracker.device` | Yes | Yes | Yes | statusbar; Activate/Inactive/Retire | Current Vehicle, Assignments, Device History; assignment row actions |
| `fleetone.vehicle.tracker.assignment` | Yes | Yes | Yes | controlled Remove | Vehicle + Device navigation |
| `fleetone.vehicle.tracker.history` | Yes, readonly | Yes | Yes | immutable evidence | Open Device |
| `fleet.vehicle` Tracker page | inherited | standard | standard | body Transfer Unit | Tracker, Location History, Device History, current GPS smart buttons; assignment row Device/Remove |
| `fleetone.transfer.unit.wizard` | modal | n/a | n/a | Confirm Transfer | current/target location, datetime, meter snapshot, reference and note |
| Tracker settings | inherited | n/a | n/a | configuration | default location, auto-rate, meter requirement, same-location policy |

Search view hard gate: all search `<group>` containers are attribute-free Odoo 19-compatible
containers; group-by behavior remains on contained filters via `context="{'group_by': ...}"`.

