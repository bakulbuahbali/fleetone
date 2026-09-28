# FleetOne PM — Predecessor Integration and Ownership

## Direct dependencies

`fleetone_base` owns PM Group, Unit PM-group assignment, FleetOne root/security foundations and Days/Miles/Hours PM buffer settings. `fleetone_vehicle` owns the hardened `fleet.vehicle` Unit master. `fleetone_component` owns Component Category used as optional PM task context. `fleetone_tracker` owns Tracker Unit and the preserved bridge hook. `fleetone_meter` owns Meter readings/replacement and supplies lifetime-effective values. `fleetone_fuel` owns Fuel transactions used for optional cumulative Fuel PM intervals. Standard direct dependencies are `base`, `mail`, `web`, `fleet`, and `uom`.

## Completed predecessors without direct dependency

Vendor, Cost, Driver, License/Certification, License, Documents, Inventory, Fluid, Transfer, Supplies, Purchase and Tire remain compatible predecessors but PM does not execute a model/XML-ID contract owned exclusively by them. Cost Code identity is already Base-owned, so adding `fleetone_cost` merely to claim integration would be unnecessary coupling.

## Authority rules

- Unit identity: `fleet.vehicle` only.
- PM Group identity: `fleetone.pm.group` only.
- Component/assembly identity: `fleetone.component.category` only.
- Meter/history/replacement: `fleetone_meter` only; PM reads lifetime-effective values.
- Fuel posting/quantity/UoM: `fleetone_fuel` only; PM consumes posted evidence.
- PM Repair Code/template/due/service evidence: `fleetone_pm`.

System-owned PM Group synchronization uses private methods with narrowly scoped elevation so FleetWise auto-generation does not require a Unit creator to hold a second PM role. That elevation does not expose a public bypass: user-facing PM operations still enforce dedicated PM roles and company rules. Auto-generated schedules created by a non-PM Unit operator are left without a PM Owner rather than assigning the superuser; a PM operator can assign a valid PM Owner later.

## Later-owner boundary

`fleetone_tickler` #21, `fleetone_repair` #22, `fleetone_workshop` #23, `fleetone_maintenance_history` #24 and all later owners are not executable dependencies. PM exports stable schedule IDs, service-package payloads and a capability-protected `complete_from_owner()` contract. A later addon may depend one-way on PM and add its bridge there.

No Core247 dependency is permitted in this standalone FleetOne line.

