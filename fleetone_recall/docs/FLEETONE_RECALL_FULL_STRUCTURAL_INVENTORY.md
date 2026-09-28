# FleetOne Recall — Full Structural Inventory

## Original active source

Latest supplied source contained **12 active files** for `fleetone_recall` after excluding **1 basename beginning with digit `0`**.

Active files:
- root: `README.md`, `__init__.py`, `__manifest__.py`
- controllers: `__init__.py`, `controllers.py`
- demo: `demo.xml`
- docs: `folder_file_structure.md`
- models: `__init__.py`, `models.py`
- security: `ir.model.access.csv`
- views: `templates.xml`, `views.xml`

The active executable implementation was tutorial scaffold: business model/controller/view/demo bodies were commented placeholders. The meaningful design contract came from `docs/folder_file_structure.md`, which specified a Recall Campaign, Unit lines, Repair/Tickler generation, vehicle/repair/tickler bridges, three workflow wizards, security, reminder jobs, reports and tests.

The excluded digit-0 manifest is backup evidence and is not an implementation baseline.

## Final model inventory

### Persistent Recall owners

1. `fleetone.recall.campaign`
   - identity, manufacturer/model/Repair Code/action type
   - manufacturer/regulatory references and instructions
   - Draft/Ready/Active/Ready-to-Close/Closed/Cancelled lifecycle
   - Unit membership, progress, counts, overdue logic, activities and reports

2. `fleetone.recall.unit.line`
   - campaign + canonical `fleet.vehicle`
   - immutable Unit/plate/model/driver/department/location snapshots
   - planned date and lifecycle
   - generated Repair/Tickler provenance and completion/skip evidence
   - unique `(campaign_id, vehicle_id)`

3. `fleetone.recall.event`
   - immutable event evidence
   - campaign/unit/source provenance
   - event actor/time/message

### Predecessor extensions

4. `fleet.vehicle` — Recall history/count/open count/last campaign and smart actions.
5. `fleetone.repair.order` — protected Recall origin and campaign backlink.
6. `fleetone.vehicle.tickler` — protected Recall origin and campaign backlink.
7. `fleetone.maintenance.history` — stored Recall provenance related from canonical Repair Order.

### Transient workflow models

8. `fleetone.recall.select.units.wizard`
9. `fleetone.recall.create.actions.wizard`
10. `fleetone.recall.skip.unit.wizard`
11. `fleetone.recall.close.wizard`

## Structural preservation decisions

| Original active item / design intent | Decision |
|---|---|
| Generic tutorial placeholder model | REJECT_WITH_REASON — no executable business contract; replaced by named Recall owners |
| Commented public tutorial controller | REJECT_WITH_REASON — no business need; avoids insecure/speculative public route |
| Commented generic views/templates/demo | REJECT_WITH_REASON — no active business data; replaced by real enterprise UI |
| Historical ACL XML ID | KEEP_AND_HARDEN — repointed to campaign + Recall User, unlink denied |
| Recall Campaign model intent | KEEP_AND_HARDEN |
| Recall Unit line intent | KEEP_AND_HARDEN |
| Vehicle smart Recall history | KEEP_AND_HARDEN |
| Repair/Tickler backlinks | KEEP_AND_HARDEN |
| Select Units wizard | KEEP_AND_HARDEN |
| Generate Actions wizard | KEEP_AND_HARDEN |
| Close wizard | KEEP_AND_HARDEN |
| Security groups/rules | KEEP_AND_HARDEN |
| Sequence/reminder/report/test intent | KEEP_AND_HARDEN |
| Manufacturer/model/Repair Code selection | KEEP_AND_HARDEN from FleetWise V6 |
| Employee/location/department snapshot | KEEP_AND_HARDEN from FleetWise V6 |
| Later Assignment/Trip/etc. integration | DEFER_WITH_CONTRACT — #26+ owners |

No valid Recall-owned business intent is silently removed.

