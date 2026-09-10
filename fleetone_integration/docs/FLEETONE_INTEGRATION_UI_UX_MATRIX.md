# FleetOne Integration — UI/UX Matrix Per Model

| Model | Search | List | Form | Extra | Enterprise actions |
|---|---:|---:|---:|---|---|
| Provider | Yes | Yes | Yes | — | Channels smart button |
| Channel | Yes | Yes | Yes | — | statusbar; Activate/Suspend/Resume/Retire; Test; Rotate Credential; Event/Profile O2M actions |
| Mapping | Yes | Yes | Yes | — | statusbar; Activate/Retire/Restore; Lines smart button; line row Open Mapping |
| Mapping Line | Yes | Yes | Yes | — | Open Mapping |
| Event | Yes | Yes | Yes | Kanban/Pivot/Graph | statusbar; Process/Retry/Dead Letter/Cancel; Source/Result/Attempts; print; Attempt O2M row action |
| Attempt | Yes | read-only | read-only | — | Open Event |
| Telemetry Device | Yes | Yes | Yes | — | statusbar; Pair/Hold/Resume/Retire; Messages/Unit actions |
| Telemetry Message | Yes | read-only | read-only | Pivot/Graph | Open Event/Device/Unit/Meter Reading |
| Sync Profile | Yes | Yes | Yes | — | statusbar; Activate/Pause/Resume/Retire/Run; Runs/Events smart buttons; O2M navigation |
| Sync Run | Yes | read-only | read-only | Pivot/Graph | Open Profile/Events; print |

Predecessor forms add smart/action buttons only where they shorten real operator work:
Tracker Unit/Rate, Unit, Vendor, Purchase, Receipt, Alert, Reporting Run and Dashboard Workspace.

### Runtime searchability note

The Integration Channel **Failed Events** Search filter uses the searchable relation
`event_ids.state` for `failed` / `dead_letter` states. The displayed `failed_event_count`
remains a live computed non-stored KPI and is not used directly as a Search View domain.
