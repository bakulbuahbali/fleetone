# FleetOne Violation — UI/UX Matrix Per Model

| Model / extension | List | Form | Search | Extra | Enterprise actions |
|---|---:|---:|---:|---|---|
| `fleetone.driver.violation` | Yes | Yes | Yes | Kanban, Calendar, Pivot, Graph | statusbar; Submit/Confirm/Appeal/Settle/Paid/Close/Reset/Cancel; smart/body/print actions |
| `fleetone.driver.violation.line` | Yes | Yes | Yes | Pivot, Graph | Open Violation/Code; row settlement |
| `fleetone.violation.code` | Yes | Yes | Yes | — | usage smart button |
| `fleetone.violation.category` | Yes | Yes | Yes | — | code smart button |
| `fleetone.violation.stage` | Yes | Yes | Yes | — | manager configuration |
| `fleetone.violation.appeal` | Yes | Yes | Yes | — | Start Review/Uphold/Reduce/Dismiss/Withdraw |
| `fleetone.violation.settlement` | Yes | Yes | Yes | — | Post/Cancel Draft; Violation/Payroll navigation |
| `fleetone.violation.point.ledger` | read-only | read-only | Yes | — | Driver/Violation navigation |
| `fleetone.violation.event` | read-only | read-only | Yes | — | Violation navigation |
| Driver / HR / Unit | inherited | inherited | predecessor | — | Violation/point smart buttons |
| Assignment / Trip / Payroll / Tracker | inherited | inherited | predecessor | — | context/reference smart buttons |
| 4 wizards | n/a | modal | n/a | — | explicit controlled confirmations |

No decorative Gantt/map/portal/dashboard is fabricated without owned business behavior.
