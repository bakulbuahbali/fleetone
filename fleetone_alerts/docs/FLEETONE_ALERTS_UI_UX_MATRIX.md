# FleetOne Alerts — UI/UX Matrix Per Model

| Model | Search | List | Form | Extra analysis | Enterprise actions |
|---|---:|---:|---:|---|---|
| `fleetone.alert.event` | Yes | Yes | Yes | Kanban, Calendar, Pivot, Graph | Statusbar; Acknowledge/Resolve/Dismiss/Reopen/Notify; Source/Rule/Delivery smart buttons; print; delivery O2M row action |
| `fleetone.alert.rule` | Yes | Yes | Yes | n/a | Run Now; Events/Executions smart buttons; subscription O2M row navigation |
| `fleetone.alert.channel` | Yes | Yes | Yes | n/a | Manager configuration |
| `fleetone.alert.subscription` | Yes | Yes | Yes | n/a | Open subscribed user |
| `fleetone.alert.delivery` | Yes | Read-only | Read-only | n/a | Open Alert |
| `fleetone.alert.execution` | Yes | Read-only | Read-only | Pivot, Graph | Open Rule |
| `fleetone.alert.digest` | Yes | Read-only | Read-only | n/a | Alerts smart button; Print Digest |
| Tracker History | inherited | inherited | inherited | n/a | Create Alert when candidate exists |
| Tracker Unit / Unit / Driver / Compliance Task / Compliance Certificate / Insurance Policy / Contract / Repair Order | predecessor | predecessor | inherited | n/a | Alerts smart button |
| Run / Acknowledge / Resolve-Dismiss / Digest wizards | n/a | n/a | Modal | n/a | Confirm/Cancel |

Advanced views are used only where they support alert triage or operational analysis.
Gantt/map/custom-JS dashboard components are deliberately not fabricated.

