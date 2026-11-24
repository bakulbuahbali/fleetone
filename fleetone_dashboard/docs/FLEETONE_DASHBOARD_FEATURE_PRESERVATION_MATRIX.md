# FleetOne Dashboard — Feature Preservation Matrix

| Baseline / predecessor contract | Decision | Final treatment |
|---|---|---|
| Addon order #37 / Dashboard visualization owner | KEEP_AND_IMPLEMENT | Dedicated Dashboard layer above Reporting #36; no #38+ dependency. |
| Tracker Unit `_prepare_dashboard_bridge_payload()` | KEEP EXACT | Method name and all eight original keys preserved. |
| `fleetone.tracker.rate.dashboard.bridge` identity | KEEP EXACT | Same model identity retained. |
| Original Tracker Dashboard bridge fields | KEEP EXACT | All twelve original field names/semantics retained. |
| `_compute_average_should_have_earned()` | KEEP | Original average behavior retained. |
| `rebuild_snapshot()` | KEEP_AND_HARDEN | Same public API; now idempotent, company-governed and uses Reporting #36 actual revenue/variance. |
| Historical ACL XML ID | KEEP_AND_HARDEN | Retained and bound to real Workspace Viewer access. |
| Invalid `.py` import in active `models/__init__.py` | REWRITE | Correct Python module import; no feature loss. |
| Dashboard/KPI/timeseries intent in design docs | KEEP_AND_COMPLETE | Workspaces, Tiles, immutable snapshots, refresh evidence, OWL UI and native analytics. |
| Reporting KPI facts | REUSE OWNER | Read `fleetone.reporting.kpi` / snapshots; never redefine Reporting ownership. |
| Alerts triage | REUSE OWNER | Aggregate/read Alert evidence; lifecycle remains #35. |
| Tracker revenue reporting facts | REUSE OWNER | Consume `fleetone.tracker.rate.report.bridge`; Tracker/Reporting remain source owners. |
| Dynamic arbitrary model/domain/code dashboard | REJECT | Fixed adapter selection only. |
| Commented tutorial controller/demo/templates | REJECT_WITH_REASON | No active FleetOne business capability. |
| Digit-prefixed basenames | REJECT | User-declared backup files. |
| Integration/Mobile/AI | DEFER_WITH_CONTRACT | #38–#40 consume Dashboard/Reporting facts; no reverse dependency. |

