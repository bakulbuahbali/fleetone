# Changelog

## 19.0.2.0.0 — Full corrected standalone build

- Rebuilt `fleetone_tracker` as FleetOne addon #11 for Odoo 19 Community.
- Preserved and hardened the active Tracker Master, Location, Rate, History and `fleet.vehicle` contracts.
- Reclaimed tracker device, device assignment and device history ownership handed off by `fleetone_vehicle`.
- Replaced predecessor legacy IMEI/serial `_sql_constraints` with Odoo 19 `models.Constraint`.
- Added controlled Transfer Unit workflow, professional statusbars, smart buttons and One2many row actions.
- Added backend context-forgery protection and immutable device evidence.
- Deferred Tool Tracker to `fleetone_tool_inventory` #30 / `fleetone_tool` #31 without executable later-addon references.
- Added 48 source test methods and deterministic static validation.

