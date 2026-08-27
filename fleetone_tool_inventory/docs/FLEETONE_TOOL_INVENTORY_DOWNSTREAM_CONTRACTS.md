# FleetOne Tool Inventory — Stable Downstream Contracts

Addon #30 may expose contracts to #31+ but never depend on them.

## #31 Tool owner

`fleetone_tool` owns Tool Kit and formal Tool Assignment. The exact Tracker-era relation names reserved for that owner are:
- `current_assignment_id`
- `assignment_history_ids`
- `preferred_tool_kit_id`

Addon #31 may call #30's stable hooks `_prepare_tool_snapshot_vals`, `_prepare_assignment_default_vals`, `_after_assignment_opened`, `_after_assignment_closed`, `_sync_current_assignment_from_history`, `action_refresh_assignment_snapshot` and the historical navigation methods.

## Later consumers

Contract/Insurance/Compliance/Alerts/Reporting/Dashboard/Integration/Mobile/AI may consume stable Tool IDs, lifecycle, condition, due dates and immutable evidence. They must not redefine Tool Inventory ownership.
