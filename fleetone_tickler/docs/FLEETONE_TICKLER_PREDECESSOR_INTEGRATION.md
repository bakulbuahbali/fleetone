
# FleetOne Tickler — Predecessor Integration

The manifest directly depends only on contracts it executes: `fleetone_base`, `fleetone_vehicle`, and `fleetone_pm` plus Odoo core.

- **Base**: root menu, company/master foundation, role hierarchy, Settings action and existing `fleetone_tickler_buffer_days` authority.
- **Vehicle**: canonical `fleet.vehicle` Unit Master and stable vehicle form inheritance chain. No duplicate Unit master.
- **PM**: `fleetone.pm.repair.code` is reused as the existing Repair Code/work-code authority and PM's final vehicle/settings inherited views are used as technical parent anchors.

`fleetone_repair` is addon #22 and therefore cannot be a dependency of addon #21. Tickler exposes `_prepare_repair_bridge_payload()`, `get_repair_candidates()` and protected `resolve_from_owner()` so the later owner can depend one-way on Tickler. The same direction rule applies to Recall, Alerts, Reporting and every later addon.



