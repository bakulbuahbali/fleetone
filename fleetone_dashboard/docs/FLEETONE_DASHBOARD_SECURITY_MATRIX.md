# FleetOne Dashboard — Security Matrix

| Role | Workspaces/Tiles | Dashboard/Drill-down | Snapshot/Run Evidence | Refresh/Export | Governance |
|---|---|---|---|---|---|
| Viewer | Read | Open / aggregate view | Read | no refresh/export | none |
| Analyst | Read | same | Read | Refresh + PDF/CSV | none |
| Auditor | Read | same | Read immutable | no mutation | audit only |
| Manager | Manage | same | Read | Refresh + export | lifecycle/configuration |
| Administrator | Manager + FleetOne Admin | same | same | same | same |

Dashboard Viewer explicitly implies Reporting Viewer and Alerts Viewer. Aggregate RPC may
use bounded sudo only after validating the selected company. Returned drill-down actions
never sudo. Snapshot/Refresh/Tracker bridge evidence has backend write protection.

