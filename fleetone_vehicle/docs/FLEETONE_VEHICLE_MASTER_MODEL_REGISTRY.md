



# FleetOne Vehicle Master Model Registry

This registry applies preservation-first decisions to the **active original** `fleetone_vehicle` source. Files whose basename begins with a digit are backups and are not implementation baseline.

| Original model / extension | Decision | Final owner / treatment |
|---|---|---|
| `fleet.vehicle` extension | KEEP_AND_HARDEN | Canonical Unit master; Base-owned fields reused and Vehicle-owned controls added here |
| `fleetone.vehicle.master` | MERGE_WITHOUT_LOSS | Canonical identity is `fleet.vehicle`; original identity/spec/lifecycle intent mapped to native/Base/Vehicle fields |
| `fleetone.vehicle.make` | MERGE_WITHOUT_LOSS | Odoo Fleet brand/manufacturer via native vehicle model |
| `fleetone.vehicle.model` | MERGE_WITHOUT_LOSS | Odoo `fleet.vehicle.model` |
| `fleetone.vehicle.trim` | DEFER_WITH_CONTRACT | Future model/template enhancement only if trucking use proves necessary |
| `fleetone.vehicle.class` | MERGE_WITHOUT_LOSS | Base-owned `fleetone.class.code` |
| `fleetone.vehicle.body.type` | MERGE_WITHOUT_LOSS | Native Odoo vehicle model/category metadata where semantics match; no duplicate master |
| `fleetone.vehicle.fuel.type` | MERGE_WITHOUT_LOSS | Native Odoo fuel-type semantics |
| `fleetone.vehicle.transmission.type` | MERGE_WITHOUT_LOSS | Native Odoo transmission semantics |
| `fleetone.vehicle.drive.type` | DEFER_WITH_CONTRACT | Vehicle technical enhancement if a real reporting use remains |
| `fleetone.vehicle.color` | MERGE_WITHOUT_LOSS | Native Odoo vehicle color |
| `fleetone.vehicle.ownership.type` | MERGE_WITHOUT_LOSS | Explicit owner/operator/lessor partner roles on `fleet.vehicle` |
| Condition Code business intent | KEEP_AND_HARDEN | New canonical `fleetone.vehicle.condition` in this addon |
| `fleetone.vehicle.picture` | KEEP_AND_HARDEN | Unit picture gallery stays vehicle-owned |
| `fleetone.vehicle.component.type`, `fleetone.vehicle.component` | MOVE_TO_NAMED_OWNER | `fleetone_component` |
| `fleetone.vehicle.license` | MOVE_TO_NAMED_OWNER | `fleetone_license` |
| `fleetone.vehicle.meter`, `fleetone.vehicle.meter.line` | MOVE_TO_NAMED_OWNER | `fleetone_meter` |
| `fleetone.vehicle.pm.group` | MERGE_WITHOUT_LOSS | Base `fleetone.pm.group`; schedule engine belongs to `fleetone_pm` |
| `fleetone.vehicle.pm.schedule` | MOVE_TO_NAMED_OWNER | `fleetone_pm` |
| `fleetone.vehicle.tickler.category`, `.template`, `.tickler` | MOVE_TO_NAMED_OWNER | `fleetone_tickler` |
| `fleetone.vehicle.tracker.device`, `.assignment`, `.history` and tracker vehicle fields | MOVE_TO_NAMED_OWNER | `fleetone_tracker` |
| `fleetone.vehicle.contract` and contract cron | MOVE_TO_NAMED_OWNER | `fleetone_contract` |
| `fleetone.vehicle.tool.link` | MOVE_TO_NAMED_OWNER | `fleetone_tool` / `fleetone_tool_inventory` |
| `maintenance.equipment`, `maintenance.request` FleetOne bridge | DEFER_WITH_CONTRACT | `fleetone_workshop` / `fleetone_repair` / maintenance-history layer |
| `stock.lot`, `stock.location`, `stock.picking`, `stock.move` vehicle bridge | DEFER_WITH_CONTRACT | `fleetone_inventory` / `fleetone_transfer` |
| `res.partner` reverse vehicle-owner/operator fields | MERGE_WITHOUT_LOSS | Partner relations stay on canonical `fleet.vehicle`; no redundant reverse master required |
| Create New Meter wizard | MOVE_TO_NAMED_OWNER | `fleetone_meter` |
| Create/Update PM wizard | MOVE_TO_NAMED_OWNER | `fleetone_pm` |

No model is rejected merely for convenience. Later-owner decisions are executable-scope corrections required by the published 40-addon dependency order and FleetWise's own separation of Unit forms.





