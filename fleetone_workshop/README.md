# FleetOne Workshop Management — Odoo 19 CE

`fleetone_workshop` is FleetOne addon **#23**. It is the internal-shop execution and capacity layer over the canonical Repair Order owned by `fleetone_repair` #22.

## What this addon owns

- Workshop Sites, Bays, Shifts, Skills and Teams.
- One Workshop Order per **Inside** Repair Order.
- Repair Job → technician/team/bay/shift assignments with overlap protection.
- Technician time capture and supervisor approval into canonical `fleetone.repair.labor`.
- Workshop Part Requests that approve into canonical `fleetone.repair.part`; location-specific average cost is read from `fleetone.inventory.master`, while Odoo Stock/Repair remain physical inventory authority.
- Versioned internal estimates, mandatory QA checklist, immutable Workshop Events.
- Unit / Driver / Repair smart navigation.
- The previously deferred FleetOne bridge on Odoo `maintenance.equipment` and `maintenance.request`.

## Owner boundary

Workshop does **not** redefine Repair Order, Repair Job, Repair Labor, Repair Part, Stock, Accounting, Vendor, PM, Tickler, Unit or Driver masters. Workshop completion moves the Repair Order only to its existing Ready-to-Close owner state; the Repair close wizard remains responsible for Meter/PM/Tickler/Stock/Vendor evidence and final closure.

## Runtime truth

Version: `19.0.2.0.2`. Source/static validation may prove package structure and contracts, but it does not prove the user's Windows Odoo install/upgrade. `CODEX_EXECUTED: NO` for the Direct Full Addon Build.


## Historical ACL compatibility

The active legacy XML ID `access_fleetone_workshop_fleetone_workshop` is retained for upgrade/reference stability, but it is rebound to the real Workshop Order and bounded to Workshop Planner with no delete permission. The old broad `base.group_user` tutorial ACL is not restored.

## Runtime Repair Cycle 1 — Odoo module-data seed authorization

Windows activation of `19.0.2.0.0` proved that the QA master `create()` guard
rejected Odoo's privileged XML data loader before `workshop_qa_data.xml` could
seed the five default checklist items. Version `19.0.2.0.1` keeps the Manager
backend gate for ordinary users but recognizes the server-side `env.su`
superuser environment used by trusted module loading and internal privileged
services. No UI permission or ordinary RPC context can set `env.su`.


## Runtime Repair Cycle 2 — Odoo computed-field searchability

The second Windows activation progressed beyond the QA seed-data defect and reached
`views/workshop_order_views.xml`, where Odoo 19 rejected the `Overdue` filter because
`fleetone.workshop.order.overdue` was a non-stored computed field without `search=`.
Version `19.0.2.0.2` keeps the field live/non-stored and adds `_search_overdue()` so
search filters translate to stored `promised_date` and `state` criteria. The complete
Workshop search-view set is now statically audited for this same computed-searchability
defect family.

