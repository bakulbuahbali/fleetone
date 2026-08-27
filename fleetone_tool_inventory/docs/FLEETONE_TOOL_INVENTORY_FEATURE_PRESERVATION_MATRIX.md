# FleetOne Tool Inventory — Feature Preservation Matrix

| Baseline / handoff | Decision | Corrected result |
|---|---|---|
| Addon #30 serialized Tool Inventory | KEEP_AND_IMPLEMENT | Canonical `fleetone.tool.inventory` asset/lifecycle/evidence engine |
| Tracker #11 Tool Inventory 49 historical fields | MERGE_WITHOUT_LOSS | 46 owner-safe fields preserved; 3 #31 relation names deferred exactly |
| Tracker #11 Tool Inventory 38 methods | KEEP | 38/38 method names retained |
| Tracker `hr.employee` Tool bridge | KEEP_AND_HARDEN | 14/14 fields, 30/30 methods retained with feature detection |
| `current_assignment_id` | DEFER_WITH_CONTRACT | Formal relation belongs to #31 Tool Assignment |
| `assignment_history_ids` | DEFER_WITH_CONTRACT | Formal relation belongs to #31 Tool Assignment |
| `preferred_tool_kit_id` | DEFER_WITH_CONTRACT | Tool Kit belongs to #31 |
| Tool Kit and Tool Assignment design rows in old #30 scaffold | MOVE_TO_NAMED_OWNER | #31 `fleetone_tool` |
| Movement / checklist / count design intent | KEEP_AND_HARDEN | Real #30 evidence models/workflows |
| Historical ACL XML ID | KEEP | `access_fleetone_tool_inventory_fleetone_tool_inventory` |
| Commented controller/demo/tutorial model | REJECT_WITH_REASON | Nonfunctional scaffold, not business capability |
| Digit-prefixed backups | REJECT | Excluded from package |
| Legacy SQL constraints | REWRITE | Odoo 19 `models.Constraint` |
