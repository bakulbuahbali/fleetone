
# FleetOne #16 Predecessor Integration Matrix

| Earlier addon | Relationship | Integration decision |
|---|---|---|
| fleetone_base | TRANSITIVE | Reuse FleetOne root/company/location conventions through Inventory; no duplicate root/menu/security foundation. |
| fleetone_security | COMPATIBILITY | Remains security/audit authority; Transfer does not invent a second generic security subsystem. |
| fleetone_vendor | TRANSITIVE | Part supplier ownership remains in Inventory/Vendor; Transfer has no vendor transaction. |
| fleetone_cost | COMPATIBILITY | No repair/expense cost-code ownership is introduced. |
| fleetone_vehicle | COMPATIBILITY | Inventory transfer does not move vehicles. |
| fleetone_component | TRANSITIVE | Existing Stock Move FleetOne fields remain authoritative through Inventory; no duplicate component engine. |
| fleetone_driver | COMPATIBILITY | No driver transaction belongs to inventory transfer. |
| fleetone_license_cert | COMPATIBILITY | No certification ownership. |
| fleetone_license | COMPATIBILITY | No vehicle-license ownership. |
| fleetone_documents | COMPATIBILITY | No duplicate document engine is required for transfer evidence. |
| fleetone_tracker | DIRECT-COMPATIBILITY | Existing active tracker bridge methods/fields are preserved, but Unit Transfer remains owned by Tracker and is never auto-driven by inventory transfer. |
| fleetone_meter | COMPATIBILITY | Inventory movement does not change vehicle meter evidence. |
| fleetone_inventory | DIRECT | Authoritative Part, Inventory Master, Odoo Stock bridge and immutable transaction ledger; its named-owner handoff assigns Transfer Inventory to addon #16. |
| fleetone_fluid | COMPATIBILITY | Fluid stock consumption evidence remains Fluid-owned; no reverse mutation. |
| fleetone_fuel | COMPATIBILITY | Fuel tank/pump/MPG/GPH workflows remain Fuel-owned; no reverse mutation. |

No later FleetOne addon is a hard dependency or executable reference.

