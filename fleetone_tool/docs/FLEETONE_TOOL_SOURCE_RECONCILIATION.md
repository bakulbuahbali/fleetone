# FleetOne Tool — Source Reconciliation Decisions

The latest supplied FleetOne composite is authoritative. Every basename beginning with a digit is excluded as user-declared backup.

| Active/source artifact or intent | Decision | Reason |
|---|---|---|
| `fleetone_tool` order #31 | KEEP | Authoritative FleetOne addon order |
| Active Tracker `_prepare_tool_bridge_payload()` | KEEP | Real predecessor/downstream bridge |
| Old generic scaffold manifest/view/demo/controller | REWRITE / REJECT_WITH_REASON | Tutorial scaffold, not working enterprise capability |
| Historical ACL XML ID `access_fleetone_tool_fleetone_tool` | KEEP | Preserve upgrade-safe XML identity |
| Tool Kit design | KEEP_AND_HARDEN | Named #31 business owner; FleetWise parity |
| Tool Inventory design inside old #31 scaffold | MOVE/REUSE OWNER #30 | Serialized Tool master already belongs to completed #30 |
| Tool Assignment design | KEEP_AND_HARDEN | Named #31 business owner; FleetWise parity |
| Tool audit intent | MERGE_WITHOUT_LOSS | Implemented as immutable `fleetone.tool.assignment.event`; serialized Tool audit remains #30 `fleetone.tool.event` |
| Tool dashboard intent | DEFER_WITH_CONTRACT | Enterprise dashboards belong to #37; #31 supplies searchable/pivot/graph data without reverse dependency |
| Employee integration | KEEP_AND_HARDEN | Reuse #30 dynamic bridge + #31 overdue/quick issue |
| Unit integration | KEEP_AND_HARDEN | Smart navigation and Quick Issue |
| Tracker integration | KEEP_AND_HARDEN | Complete exact Tool Assignment handoff |
| Assignment/Trip/Workshop context | KEEP_WITH_OWNER_BOUNDARY | Provenance/navigation only; no lifecycle ownership theft |
| Reporting/custody print | KEEP_AND_HARDEN | QWeb custody/handover report |
| Later Contract/Compliance/Alerts/Reporting/Dashboard/API/Mobile/AI | DEFER_WITH_CONTRACT | #31 may publish IDs/evidence but cannot depend on #32+ |
| legacy `_sql_constraints` | REWRITE | Odoo 19 `models.Constraint` |
| digit-prefixed files | REJECT | User-declared backup rule |
