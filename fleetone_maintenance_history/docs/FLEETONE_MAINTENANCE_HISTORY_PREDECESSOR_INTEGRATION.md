# Predecessor Integration Matrix

Addon #24 may depend only on earlier FleetOne layers. Direct integrations used by this addon are deliberately limited to owners required for Maintenance History.

| Predecessor | Contract consumed |
|---|---|
| fleetone_base | Unit ID, Department, Location, Cost Code, company/security foundation, settings app |
| fleetone_vehicle | enterprise Unit Master form and lifecycle context |
| fleetone_component | Component Category used as FleetWise Assembly equivalent |
| fleetone_driver | mechanic/driver identity used by Repair labor |
| fleetone_meter | posted meter evidence linked to Repair Orders |
| fleetone_inventory | canonical Part master and stock context exposed through Repair Parts |
| fleetone_pm | Repair Code and Unit PM Schedule links |
| fleetone_tickler | Unit Tickler links |
| fleetone_repair | canonical Repair Order, Job, Labor, Part, Part Transaction, Update Log |
| fleetone_workshop | canonical internal Workshop execution summary, assignments, approved time, and QA evidence |

## Ownership rule

This addon does not write Repair, PM, Tickler, Inventory, Meter, or Workshop business state. It only creates its own protected snapshots and user-owned saved filters.

## Cross-addon integrity hardening

- Repair/Workshop remain canonical owners; History never changes their lifecycle state.
- Workshop child evidence (Assignment, Time Entry, QA Check) refreshes History because those child writes can change Workshop metrics without writing the Workshop Order header.
- FleetOne Base/PM **Replace & Delete** master-code workflows remain operational. Department, Location, Cost Code, and Repair Code references inside protected snapshots are moved under a private History owner token before the canonical merge continues. The transaction remains atomic.
- Addons #25-#40 are not imported and are not dependencies. Later owners may consume History one-way.

