
# FleetOne Tire — UI/UX Matrix Per Model

| Model / extension | Form | List | Search | Other | Enterprise actions |
|---|---:|---:|---:|---|---|
| `fleetone.tire` | Yes | Yes | Yes | Kanban, Pivot, Graph | statusbar; Move/Mount, Inspect, Flat, Retread, Scrap; 8 smart-navigation buttons; body Duplicate/Card/Barcode; One2many row buttons; dedicated Lifecycle Analysis action |
| `fleetone.tire.definition` | Yes | Yes | Yes | — | Tire smart button; manager-maintained master |
| `fleetone.tire.manufacturer` | Yes | Yes | Yes | — | Tire smart button; manager-maintained master |
| `fleetone.tire.location` | Yes | Yes | Yes | — | Tire smart button; placement-semantics protection |
| `fleetone.tire.move` | read-only | Yes | Yes | — | Tire/From Unit/To Unit navigation; immutable evidence |
| `fleetone.tire.flat` | Yes | Yes | Yes | Pivot, Graph | Draft→Posted statusbar; Tire/Vendor smart navigation |
| `fleetone.tire.retread` | Yes | Yes | Yes | Pivot, Graph | Draft→Posted statusbar; Tire/Vendor smart navigation |
| `fleetone.tire.inspection` | Yes | Yes | Yes | Pivot, Graph | Draft→Posted statusbar; Tire smart navigation |
| `fleet.vehicle` | inherited | standard | standard | — | Mounted Tires + Tire Moves smart buttons; mounted Tire One2many; **Bulk Tire Inspection** body button |
| `fleetone.part` | inherited | existing | existing | — | Tires smart button; Manager Tire procurement classification tab |
| `purchase.order` / line | inherited | existing | existing | — | Purchased Tires smart button; line Create/Open Serialized Tires buttons |
| `fleetone.fuel.ticket` | inherited | existing | existing | existing analytics | Mounted Tires smart button; no duplicate mileage logic |
| `fleetone.vendor` | inherited | existing | existing | — | Purchased Tires, Tire Repairs, Retreads smart buttons |
| Move/Scrap/Purchase/Bulk Inspection wizards | modal | n/a | n/a | One2many bulk lines | explicit confirm/cancel; context-sensitive warnings |

All eight independently browsed Tire persistent models have dedicated Odoo 19 Search and List views. Simple master codes do not receive decorative fake statusbars because they do not have a real workflow.

