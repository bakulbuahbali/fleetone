# FleetOne Dashboard Security

Roles: **Dashboard Viewer**, **Dashboard Analyst**, **Dashboard Auditor**, **Dashboard
Manager**, and **Dashboard Administrator**. Viewer receives Reporting Viewer and Alerts
Viewer so dashboard drill-down is explicit role inheritance rather than hidden privilege
escalation. Analyst may refresh/export; Manager governs Workspaces/Tiles; Auditor is
read-only evidence; Administrator includes FleetOne Administrator scope.

Dashboard aggregate services may use bounded sudo only after company scope is validated.
They return aggregate values, not unrestricted source records. Drill-down actions never
sudo and therefore still require the current user's predecessor ACL/record-rule access.
Metric Snapshot and Refresh Run records are internal evidence and cannot be forged or
edited by RPC/import. Tracker dashboard bridge rows are generated through the governed
rebuild service.

No arbitrary model/domain/Python evaluator exists in Dashboard configuration.

