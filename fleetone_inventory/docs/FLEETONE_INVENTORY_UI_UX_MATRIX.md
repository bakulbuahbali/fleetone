# FleetOne Inventory — UI/UX Matrix

| Model / extension | List | Search | Form | Enterprise operations |
|---|---:|---:|---:|---|
| `fleetone.part` | YES | YES | YES | Lifecycle statusbar/actions; Product, Locations, On Hand, Moves, History smart buttons; Inventory Master O2M row open. |
| `fleetone.inventory.bin` | YES | YES | YES | Parts smart button; archive-safe master. |
| `fleetone.inventory.master` | YES | YES | YES | Low-stock ribbon; Part/Quants/Moves/Reordering/History smart buttons; replenishment, suppliers, stock and controlled cost snapshots. |
| `fleetone.inventory.adjustment` | YES | YES | YES | Statusbar; Mark Ready/Post/Sync/Cancel/Reset; Physical Inventory + History smart buttons; Quantity/Part Cost O2M row actions. |
| `fleetone.inventory.quick.receive` | YES | YES | YES | Statusbar; Post/Sync; Odoo Receipt + History smart buttons; commercial snapshot and Part/Inventory Master row actions. |
| `fleetone.inventory.return` | YES | YES | YES | Statusbar; Post/Sync; Odoo Return + History smart buttons; return-cost and Part/Inventory Master row actions. |
| `fleetone.inventory.transaction` | YES | YES | YES read-only | Part/Picking/Stock Move smart navigation; before/after quantity/cost evidence. |
| `stock.location` | dedicated FleetOne list | dedicated search | dedicated FleetOne form | Inventory Profile smart button; Bin/Shelf O2M. |
| `fleet.vehicle` | inherited | native | inherited | Inventory Moves smart button and inventory-context tab. |
| `res.config.settings` | n/a | n/a | inherited | Inventory warehouse, low-stock activity/defaults and future Fuel/Fluid bridge settings. |

