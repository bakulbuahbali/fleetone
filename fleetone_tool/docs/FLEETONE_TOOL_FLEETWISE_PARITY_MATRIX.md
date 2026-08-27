# FleetOne Tool — FleetWise Version 6 Parity

| FleetWise target | FleetOne #31 adaptation | Status |
|---|---|---|
| Tool Tracker tracks tools/equipment by vehicle and/or employee | Tool Assignment requires Employee and/or Unit | IMPLEMENTED |
| Standard Tool Kit for employee or vehicle | `fleetone.tool.kit` with generic/Employee/Unit scope | IMPLEMENTED / HARDENED |
| Tool Inventory is expensive/serialized equipment | Reuses serialized owner `fleetone.tool.inventory` #30 | OWNER-SAFE |
| Tool Assignment accepts Employee Code and/or Unit ID | Odoo Many2one Employee and/or Unit | IMPLEMENTED |
| Standard Tool Kit can be loaded | Load Kit + exact serialized references + descriptive requirements | IMPLEMENTED / EXPANDED |
| Unlimited Tool Inventory items per assignment | Unlimited One2many serialized custody lines | IMPLEMENTED |
| Assignment/history over time | Controlled issue/return timestamps + immutable event ledger | ENTERPRISE HARDENING |
| Operational retrieval/search | Search/List/Form/Kanban/Calendar/Pivot/Graph where useful | ODOO 19 ADAPTATION |
| Vehicle/Employee navigation | Smart buttons + Quick Issue actions | IMPLEMENTED |

FleetOne intentionally adapts the business behavior to Odoo relational IDs and governed lifecycle rather than reproducing the legacy desktop interface pixel-for-pixel.
