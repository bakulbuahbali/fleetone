# Changelog

## 19.0.2.0.0

- Rebuilt FleetOne addon #27 from the latest active composite source.
- Excluded all basenames beginning with digit `0` as user-declared backups.
- Replaced the tutorial scaffold with an enterprise Trip domain while preserving
  the active Tracker bridge `_prepare_trip_bridge_payload` and historical ACL ID.
- Added route planning, stop execution, generic manifest, pre/post-trip
  inspections, bounded expenses, immutable events, tracker snapshots, Assignment
  provenance, meter/fuel navigation and operational KPI.
- Added controlled Draft → Planned → En Route → Completed / Cancelled lifecycle.
- Added professional Search/List/Form/Kanban/Calendar/Pivot/Graph UX, statusbar,
  smart/body/One2many actions and QWeb reports.
- Added company-aware security, owner-safe Tickler handoff, schedule review cron,
  Hard Gate 0–15 documentation and deterministic source validator.
- Legacy `_sql_constraints` is forbidden; Odoo 19 `models.Constraint` is used.
