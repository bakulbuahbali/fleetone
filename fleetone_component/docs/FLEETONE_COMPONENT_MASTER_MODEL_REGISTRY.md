# FleetOne Component — Master Model Registry

This registry records ownership decisions after reconciling the original active Component addon, the finished FleetOne Vehicle ownership handoff, the 40-addon dependency order, and FleetWise V6.

| Model / contract | Decision | Owner / treatment | Reason |
|---|---|---|---|
| `fleetone.component.category` | KEEP_AND_HARDEN | `fleetone_component` | Component/assembly classification hierarchy. |
| `fleetone.component.brand` | KEEP_AND_HARDEN | `fleetone_component` | Component manufacturer/brand reference. |
| `fleetone.component.model` | KEEP_AND_HARDEN | `fleetone_component` | Component model/specification reference. |
| `fleetone.component.template` | KEEP_AND_HARDEN | `fleetone_component` | Canonical FleetOne Component Code/template; classification, serial policy, warranty, service policy. |
| `fleetone.component.registry` | KEEP_AND_HARDEN | `fleetone_component` | Canonical physical/serialized component identity and current lifecycle state. |
| `fleetone.component.event` | KEEP_AND_HARDEN | `fleetone_component` | Immutable lifecycle/service evidence; no longer allowed to retroactively drive Registry state. |
| `fleetone.component.warranty` | KEEP_AND_HARDEN | `fleetone_component` | Component-specific warranty policy and reminder contract. |
| `fleetone.component.meter` | KEEP_AND_HARDEN | `fleetone_component` | Component runtime/usage readings only; not a duplicate vehicle-meter replacement/history engine. |
| `fleetone.component.attachment` | KEEP_AND_HARDEN | `fleetone_component` | Component evidence/document metadata backed by `ir.attachment`. |
| `fleet.vehicle` component extension | KEEP_AND_HARDEN | `fleetone_component` extending `fleetone_vehicle` | Smart navigation and derived primary Engine/Transmission/Battery; `fleet.vehicle` remains sole Unit master. |
| `stock.move` component bridge | KEEP_AND_HARDEN | `fleetone_component` bounded standard-Odoo bridge | Records component stock evidence when explicitly enabled; inventory engine remains standard Odoo / later FleetOne Inventory. |
| `maintenance.request` component bridge | KEEP_AND_HARDEN | `fleetone_component` bounded standard-Odoo bridge | Records repair/inspection evidence when enabled; FleetOne Repair/Workshop remain later owners. |
| `res.config.settings` extension | KEEP_AND_HARDEN | `fleetone_component` | Component options and bridge controls. |
| `fleetone.vehicle.component.type` | MOVE_TO_NAMED_OWNER | `fleetone_component` compatibility façade | Explicitly transferred by corrected `fleetone_vehicle`; maps legacy Component Type to canonical Component Template. |
| `fleetone.vehicle.component` | MOVE_TO_NAMED_OWNER | `fleetone_component` compatibility façade | Explicitly transferred by corrected `fleetone_vehicle`; maps legacy Unit Component contract to canonical Registry lifecycle. |
| Install/Remove/Replace transient models | KEEP_AND_HARDEN | `fleetone_component` | Controlled lifecycle UX; no generic approval engine. |
| `fleetone.vehicle.master` | REJECT_WITH_REASON | none | A second Unit master is forbidden; finished FleetOne Vehicle uses Odoo `fleet.vehicle`. |
| Vehicle license/permit | MOVE_TO_NAMED_OWNER | `fleetone_license` | FleetWise separates Unit License & Permit from Unit Component. |
| Vehicle meter replacement/history | MOVE_TO_NAMED_OWNER | `fleetone_meter` | Component readings are not the Unit meter engine. |
| Unit PM schedule/due engine | MOVE_TO_NAMED_OWNER | `fleetone_pm` | Component template service hints/reminders do not own Unit PM. |
| Repair/workshop engine | MOVE_TO_NAMED_OWNER | `fleetone_repair` / `fleetone_workshop` | Component exposes warranty/history extension points only. |
| Recall campaign engine | MOVE_TO_NAMED_OWNER | `fleetone_recall` | Component event type can hold evidence; campaign orchestration remains later. |
| Inventory transfer engine | MOVE_TO_NAMED_OWNER | `fleetone_inventory` / `fleetone_transfer` | Component only has a bounded `stock.move` bridge. |
| Accounting posting | MOVE_TO_NAMED_OWNER | future FleetOne finance/accounting foundation | Event costs are snapshots/classification only; no journal posting here. |

No model or capability was silently removed because another addon may become richer later. Ownership is one-directional and explicit.




