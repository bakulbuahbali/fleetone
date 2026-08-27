# FleetOne Tool — Feature Preservation Matrix

| Source capability / contract | Decision | Corrected result |
|---|---|---|
| Addon #31 Tool Kit + Tool Assignment ownership | KEEP_AND_HARDEN | Formal owner implemented without later dependencies |
| Active `_prepare_tool_bridge_payload()` | KEEP | Same payload meaning preserved |
| Tracker Tool Kit 30-field public contract | KEEP_AND_HARDEN | Preserved on `fleetone.tool.kit` |
| Tracker Tool Kit 30-method public contract | KEEP_AND_HARDEN | Method names preserved |
| Tracker Tool Kit Line 14-field public contract | KEEP_AND_HARDEN | Preserved on `fleetone.tool.kit.line` |
| Tracker Tool Kit Line 5-method public contract | KEEP_AND_HARDEN | Method names preserved |
| Tracker Tool Assignment fields/count/action | MOVE_TO_NAMED_OWNER | Completed in #31 |
| #30 `current_assignment_id` | DEFERRED_RELATION → COMPLETE | Completed by owner-safe `_inherit` |
| #30 `assignment_history_ids` | DEFERRED_RELATION → COMPLETE | Completed by owner-safe `_inherit` |
| #30 `preferred_tool_kit_id` | DEFERRED_RELATION → COMPLETE | Completed by owner-safe `_inherit` |
| Serialized Tool lifecycle | PRESERVE_OWNER | Remains #30; #31 calls hooks/actions |
| FleetWise Employee and/or Unit holder | KEEP_AND_HARDEN | Employee/Unit plus optional Driver/provenance |
| Unlimited assigned Tool Inventory items | KEEP_AND_HARDEN | Unlimited serialized custody lines |
| Partial return | ENTERPRISE HARDENING | Line-level lifecycle prevents false header closure |
| Damaged/unserviceable return | ENTERPRISE HARDENING | Routed to #30 Maintenance |
| Missing Tool | ENTERPRISE HARDENING | Manager-governed Lost transition + evidence |
| Generic tutorial controller/demo/template | REJECT_WITH_REASON | Nonfunctional scaffold / unnecessary attack surface |
| Digit-prefixed basenames | REJECT | Backup artifacts excluded |
| Legacy `_sql_constraints` | REWRITE | Odoo 19 `models.Constraint` only |
