
# FleetOne Tickler — Odoo 19 Community

`fleetone_tickler` owns FleetOne's non-essential Unit maintenance findings. It restores the Tickler contracts previously registered for movement out of the Vehicle foundation, implements the FleetWise Unit Tickler and Due Tickler concepts, and stops before the later corrective-repair transaction boundary.

## Core flow

A Tickler records a Unit, Repair Code, finding, responsibility, due control and lifecycle. Unit and Repair Code become immutable once the record exists, matching FleetWise identity semantics. Draft findings can be opened, due/warning/overdue/escalated status is derived from dates, and resolution creates immutable event evidence. The fast **Report Finding** wizard supports failed pre-trip/inspection observations without inventing a separate inspection-history engine.

The **Repair Handoff Package** modernizes FleetWise's tagged-record screen with ordinary Odoo multi-selection and a controlled preview package. Because `fleetone_repair` is addon #22, this addon does not create Repair Orders and has no forward dependency. It exposes a stable payload/capability contract for the later owner.

## Ownership and integration

The canonical models are `fleetone.vehicle.tickler`, `fleetone.vehicle.tickler.category`, `fleetone.vehicle.tickler.template`, and immutable `fleetone.tickler.event`. `fleet.vehicle` remains the sole Unit master. `fleetone.pm.repair.code` is reused as the existing Repair Code/work-code authority rather than duplicated.

Direct FleetOne dependencies are limited to `fleetone_base`, `fleetone_vehicle`, and `fleetone_pm`; all are earlier in the published order. No Core247 or later FleetOne dependency is present.

## Odoo 19 and security

Legacy `_sql_constraints` are not used. Database invariants use `models.Constraint`; inherited views use technical XPath anchors, not `string` selectors; views use Odoo 19 `<list>` and direct visibility expressions. Tickler Viewer/User/Auditor/Manager/Admin roles are backed by ACLs, company record rules and backend method checks. Immutable event creation uses a process-local capability; lifecycle fields cannot be mutated through RPC by merely bypassing the UI.

## Validation status

The package includes deterministic source validation and 39 Odoo runtime test methods. Windows activation attempt #1 reached real Odoo runtime and failed on a legacy search-view structure before installation completed. Version `19.0.2.0.3` additionally closes the controlled safe-delete owner path needed by deterministic Demo Reset. The Tickler Manager has a narrow Event read+unlink ACL bridge, while direct Event deletion remains blocked by the existing process-local capability guard. A successful upgrade and Demo Reset execution are still not claimed until they actually pass in the target environment.





## Digital Inspections 19.0.3.0.0

This full addon is included in the seven-addon Digital Inspections batch. Read README_UPGRADE_ID.md, MANUAL_DIGITAL_INSPECTIONS_ID.md and UAT_DIGITAL_INSPECTIONS_ID.md in the package root. AlertOne integration is deferred. Runtime acceptance on the target Odoo 19 database is required.
