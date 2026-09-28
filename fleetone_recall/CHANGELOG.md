# Changelog

## 19.0.2.0.0

- Rebuilt `fleetone_recall` from the latest active FleetOne source while excluding every basename beginning with digit `0`.
- Replaced the nonfunctional tutorial scaffold with a FleetWise-style Recall Campaign engine.
- Added controlled Unit selection with manufacturer/model/class/department/location filtering and operational snapshots.
- Added canonical Repair Order or Tickler generation without duplicating predecessor ownership.
- Added Repair/Tickler provenance, Unit smart navigation, and Recall provenance in Maintenance History.
- Added Draft → Ready → Active → Ready to Close → Closed lifecycle, manager skip/cancel/close controls, progress synchronization and overdue follow-up cron.
- Added immutable Recall audit events and multi-company security.
- Added enterprise campaign/unit/event list/form/search/kanban/pivot/graph UX, statusbars, smart buttons, One2many actions and QWeb Recall Brief/Progress reports.
- Replaced legacy ACL scaffold semantics while preserving historical ACL XML ID `access_fleetone_recall_fleetone_recall`.
- Added Hard Gate 11 database identifier / ORM naming validation, legacy SQL constraint detection, Odoo 19 search-group checks and dependency-direction checks.

