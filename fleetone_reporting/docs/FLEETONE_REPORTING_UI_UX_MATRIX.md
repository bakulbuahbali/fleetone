
# FleetOne Reporting — UI/UX Matrix

| Model | Search | List | Form | Analytical / enterprise interaction |
|---|---|---|---|---|
| `fleetone.reporting.report` | Yes | Yes | Yes | lifecycle statusbar; Run action; Runs smart button; inline run row action |
| `fleetone.reporting.run` | Yes | Yes | Yes | Draft→Running→Done/Failed/Cancelled statusbar; Execute/Retry/Cancel/PDF/CSV; Lines/Report/Export smart buttons; inline source drill-down |
| `fleetone.reporting.line` | Yes | Yes | Yes read-only | immutable; Pivot + Graph; Open Source / Open Run |
| `fleetone.reporting.saved.filter` | Yes | Yes | Yes | Run Now and Open Report |
| `fleetone.reporting.schedule` | Yes | Yes | Yes | Active/Paused statusbar; Run Now/Pause/Resume; Runs smart button and inline execution history |
| `fleetone.reporting.kpi` | Yes | Yes | Yes | Refresh Snapshot; Snapshot smart button; inline snapshot history |
| `fleetone.reporting.kpi.snapshot` | Yes | Yes | Yes read-only | immutable; Pivot + Graph; KPI drill-down |
| `fleetone.tracker.rate.report.bridge` | Yes | Yes | Yes read-only | Pivot + Graph; Tracker History / Rate drill-down |

The Tracker History owner form gains a Reporting page and “Refresh Reporting Bridge” action. The Unit form gets a report-history smart button without transferring Unit ownership to Reporting.


