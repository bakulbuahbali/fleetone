
# FleetOne Tickler — FleetWise Version 6 Parity

| FleetWise behavior | FleetOne implementation |
|---|---|
| Unit Tickler tracks non-essential maintenance to remember for a later service visit | Canonical `fleetone.vehicle.tickler` finding/work-needed transaction. |
| Unit ID and Repair Code are first entered and cannot later be changed | `vehicle_id` + required `repair_code_id` are backend-immutable after create. |
| Other Tickler information remains editable | User may update finding, responsibility, timing, category/template, notes while lifecycle/identity stays controlled. |
| Due Tickler form shows currently due Unit Ticklers | Dedicated Due Ticklers action uses computed due/overdue/escalated status. |
| Tag all / clear / manually select due Ticklers | Native Odoo multi-record selection plus Repair Handoff Package Select All/Clear All. No shared persisted tag state. |
| Create ROs for tagged Ticklers | Deferred one-way because Repair is the next addon. Stable payload + owner capability are implemented now; no dishonest forward dependency. |
| Preview due Ticklers | QWeb Due Ticklers report plus printable Tickler detail. |
| Refresh | Odoo actions/search re-query current data; no duplicate desktop Refresh engine needed. |
| Pre Trip Inspection can record failed inspection findings | Report Finding wizard captures failed/non-essential observation directly as a Tickler; full inspection ownership is not duplicated. |



