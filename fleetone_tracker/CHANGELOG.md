## 19.0.2.2.0 — 2026-10-13

Batch03 berdasarkan export 20261013-012107; rincian ada pada README_BATCH03_ID.md.

# Changelog

## 19.0.2.0.2 — 2026-10-12 — Runtime Cleanliness R2

Effective label and unsupported tracking parameter corrections. R1 business changes preserved. Source checks strengthened to include False-valued parameters and related metadata. Target Windows runtime/UI validation pending.


## 19.0.2.0.1 — 2026-10-12 — Runtime Cleanliness R1

compute storage separation; release validation metadata; release version; unique field labels; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.2.0.0 — Full corrected standalone build

- Rebuilt `fleetone_tracker` as FleetOne addon #11 for Odoo 19 Community.
- Preserved and hardened the active Tracker Master, Location, Rate, History and `fleet.vehicle` contracts.
- Reclaimed tracker device, device assignment and device history ownership handed off by `fleetone_vehicle`.
- Replaced predecessor legacy IMEI/serial `_sql_constraints` with Odoo 19 `models.Constraint`.
- Added controlled Transfer Unit workflow, professional statusbars, smart buttons and One2many row actions.
- Added backend context-forgery protection and immutable device evidence.
- Deferred Tool Tracker to `fleetone_tool_inventory` #30 / `fleetone_tool` #31 without executable later-addon references.
- Added 48 source test methods and deterministic static validation.

