
# FleetOne Assignment — UI/UX Matrix Per Model

| Model / extension | List | Form | Search | Extra analysis | Buttons / workflow |
|---|---:|---:|---:|---|---|
| `fleetone.assignment` | Yes | Yes | Yes | Kanban, Calendar | Statusbar; Approve, Back to Draft, Start, Hold, Resume, Reassign, Close; smart Units/Drivers/Lines/Periods/History/Partner; body Quick Assign/Candidates/Print |
| `fleetone.assignment.line` | Yes | Yes | Yes | Pivot, Graph | Open Unit/Driver/Tracker/Period; Reassign row button |
| `fleetone.driver.assignment` | Yes | Yes | Yes | n/a | Evidence fields read-only; controlled Close/Reopen only for bridge periods; Open Assignment/Unit/Driver smart navigation |
| `fleetone.assignment.history` | Yes read-only | Yes read-only | Yes | n/a | Open parent/line/source entities only |
| `fleetone.assignment.stage` | Yes | Yes | Yes | n/a | Manager configuration |
| `fleetone.assignment.type` | Yes | Yes | Yes | n/a | Manager configuration |
| `fleetone.assignment.policy` | Yes | Yes | Yes | n/a | Manager configuration |
| `fleetone.assignment.rule` | Yes | Yes | Yes | n/a | Preview Candidate Drivers |
| `fleet.vehicle` | inherited | inherited | predecessor | n/a | Assignment + Current Assignment smart buttons; current Driver cannot bypass active Assignment |
| `fleetone.driver` | inherited | inherited | predecessor | n/a | Assignment + Unit/Driver Period smart buttons |
| `hr.employee` | inherited | inherited | standard | n/a | Assignment smart button |
| `res.partner` | inherited | inherited | standard | n/a | Operational Assignment smart button |
| `fleetone.tracker.unit` | inherited | inherited | predecessor | n/a | Assignment smart button; active bridge payload preserved |
| Quick Assign / Reassign / Close wizards | n/a | Modal | n/a | n/a | Explicit Confirm/Cancel actions |

Gantt or map functionality is not fabricated merely to look advanced. UI
components are included only when an actual enterprise operation exists behind
them.

