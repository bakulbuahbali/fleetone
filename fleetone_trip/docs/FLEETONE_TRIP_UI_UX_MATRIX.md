



# FleetOne Trip — UI/UX Matrix Per Model

| Model | List | Form | Search | Extra | Enterprise actions |
|---|---:|---:|---:|---|---|
| `fleetone.trip` | Yes | Yes | Yes | Kanban, Calendar | Plan/Start/Complete/Cancel, statusbar, smart/body/O2M actions |
| `fleetone.trip.route` | Yes | Yes | Yes | embedded stops | Trips smart button |
| `fleetone.trip.tag` | Yes | Yes | Yes | — | configuration |
| `fleetone.trip.stop` | Yes | Yes | Yes | — | Arrive/Depart/Skip |
| `fleetone.trip.line` | Yes | Yes | Yes | Pivot, Graph | Load/Deliver/Cancel |
| `fleetone.trip.expense` | Yes | Yes | Yes | Pivot, Graph | Manager Approve/Reject |
| `fleetone.trip.inspection.template` | Yes | Yes | Yes | embedded checklist | Inspection navigation |
| `fleetone.trip.inspection` | Yes | Yes | Yes | embedded results | Reload/Post/Create Ticklers |
| `fleetone.trip.event` | Read-only | Read-only | Yes | — | Open Trip |
| route/template lines | embedded | parent-managed | n/a | — | no fake top-level menus |
| predecessor extensions | inherited | inherited | predecessor | — | bounded Trip smart navigation |




