
# FleetOne Purchase — Predecessor Integration Matrix

FleetOne order is one-way. Addon #18 may consume only Odoo and FleetOne predecessors; it must not hard-depend on #19+.

| Predecessor | Relationship | Purchase treatment |
|---|---|---|
| `fleetone_base` #1 | Direct | FleetOne category/settings app foundation and canonical Unit/Company conventions. |
| `fleetone_security` #2 | Compatibility/transitive | Project security foundation remains intact; Purchase defines a domain-specific privilege without replacing it. |
| `fleetone_vendor` #3 | Direct | Qualified Parts Supplier, partner/payment/tax/purchase defaults, Vendor History purchase/receipt events. |
| `fleetone_cost` #4 | No direct executable contract | Purchase does not invent cost-code ownership; later accounting/repair owners may consume PO cost context. |
| `fleetone_vehicle` #5 | Transitive/compatibility | Canonical `fleet.vehicle` is optional PO context; no second Unit model. |
| `fleetone_component` #6 | Transitive through Inventory | Stock/component bridges remain predecessor-owned. |
| `fleetone_driver` #7 | No direct executable contract | No employee purchasing owner is invented here. |
| `fleetone_license_cert` #8 | No direct executable contract | Not a Purchase concern. |
| `fleetone_license` #9 | No direct executable contract | Not a Purchase concern. |
| `fleetone_documents` #10 | No direct executable contract | Odoo/FleetOne document hooks may extend later; no artificial dependency. |
| `fleetone_tracker` #11 | No direct executable contract | Not a Purchase concern. |
| `fleetone_meter` #12 | No direct executable contract | Not a Purchase concern. |
| `fleetone_inventory` #13 | Direct | Part, Inventory Master, low/high stock, Quick Receive, Vendor Return, protected WAC API, immutable Purchase transaction evidence. |
| `fleetone_fluid` #14 | Compatibility-only | Purchase does not import fluid transaction owner; fluid Parts can still be stockable products. |
| `fleetone_fuel` #15 | Compatibility-only | No purchase hard coupling to tank/fuel transaction engine. |
| `fleetone_transfer` #16 | Completed predecessor, no direct API | Both use Inventory/Odoo Stock; no artificial dependency. |
| `fleetone_supplies` #17 | Completed predecessor, no direct API | Both use Inventory/Odoo Stock; no artificial dependency. |

Manifest direct FleetOne dependencies are therefore `fleetone_base`, `fleetone_vendor`, and `fleetone_inventory`; required transitive predecessors remain installed through their own manifests.

