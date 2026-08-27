# FleetOne Tool — Stable Downstream Contracts

Addon #31 may expose stable contracts to #32+ but must never depend on later addons.

Downstream consumers may reference:

- `fleetone.tool.kit` and `fleetone.tool.kit.line` for standard kit definitions;
- `fleetone.tool.assignment` for custody headers;
- `fleetone.tool.assignment.line` for serialized issue/return evidence;
- immutable `fleetone.tool.assignment.event` for audit chronology;
- Tool Inventory #30 remains the serialized Tool asset identity.

Later Contract/Insurance/Compliance/Alerts/Reporting/Dashboard/Integration/Mobile/AI addons may consume these records without redefining their ownership or mutating protected lifecycle fields directly.
