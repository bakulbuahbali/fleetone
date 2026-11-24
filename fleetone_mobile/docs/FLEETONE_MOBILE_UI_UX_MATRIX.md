
# FleetOne Mobile — UI/UX Matrix Per Model

| Model | Search | List | Form | Extra | Enterprise actions |
|---|---:|---:|---:|---|---|
| `fleetone.mobile.device` | Yes | Yes | Yes | Kanban | Pair, Suspend, Resume, Revoke; Sessions/Sync/Inbox/GPS smart buttons; Test Inbox body action; O2M row navigation |
| `fleetone.mobile.session` | Yes | Read-only | Read-only | — | Revoke; Device navigation |
| `fleetone.mobile.sync` | Yes | Read-only | Read-only | Pivot, Graph | Process, Retry, Dead Letter; Source/Result navigation |
| `fleetone.mobile.push` | Yes | Read-only | Read-only | — | Delivered/Cancel; Source navigation |
| `fleetone.mobile.media` | Yes | Read-only | Read-only | — | Source navigation |
| `fleetone.mobile.gps` | Yes | Read-only | Read-only | Pivot, Graph | Evidence review |
| Tracker Unit / Unit / Driver | predecessor | predecessor | inherited | — | Mobile Device/GPS smart buttons |
| Assignment / Trip / Workshop Assignment / Alert | predecessor | predecessor | inherited | — | Mobile Sync evidence smart button |

