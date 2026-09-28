
# FleetOne Tire — Feature Preservation Matrix

| Baseline / intended contract | Decision | Corrected evidence |
|---|---|---|
| Active `__init__.py`, controller/model/view/template/demo filenames | KEEP_AS_COMPATIBILITY | Retained as safe focused imports or no-op compatibility files. |
| `00__manifest__.py`, `models/00__init__.py` | IGNORE_BACKUP | Explicit user backup rule; not shipped. |
| Tutorial `fleetone_tire.fleetone_tire` example class | REJECT_WITH_REASON | Commented/non-executable tutorial artifact, not a business entity. |
| Public tutorial controllers/templates | REJECT_WITH_REASON | Commented/non-executable and no FleetWise requirement; no public attack surface added. |
| Legacy ACL XML ID `access_fleetone_tire_fleetone_tire` | KEEP_AND_HARDEN | Same XML ID now targets real `fleetone.tire`, Tire User, no unlink. |
| Tire Definition/size/steer-drive master | IMPLEMENT/HARDEN | `fleetone.tire.definition`. |
| Tire Manufacturer master | IMPLEMENT/HARDEN | `fleetone.tire.manufacturer`. |
| Tire Location/position + mounted semantics | IMPLEMENT/HARDEN | `fleetone.tire.location`; mounted flag controls distance collection. |
| Tire Inventory serialized master | IMPLEMENT/HARDEN | `fleetone.tire`, unique max-15 Tire ID. |
| Mount / dismount / rotate / transfer | IMPLEMENT/HARDEN | controlled movement wizard + immutable movement evidence + occupied-position guard. |
| Scrap | IMPLEMENT/HARDEN | Manager-only terminal wizard, immutable history retained. |
| Tire inspections / tread recommendations | IMPLEMENT/HARDEN | per-Tire event plus Unit bulk-inspection wizard, Draft→Posted evidence. |
| Flat / repair Vendor cost | IMPLEMENT/HARDEN | `fleetone.tire.flat` Draft→Posted snapshot/cost history. |
| Retread Vendor cost | IMPLEMENT/HARDEN | `fleetone.tire.retread` with cumulative lifecycle mileage preserved. |
| Actual mileage update from Fuel Tickets | MERGE_WITHOUT_DUPLICATE_ENGINE | Fuel posts Meter; Meter post checkpoints mounted Tires using lifetime continuity. |
| Inventory integration | KEEP_NAMED_AUTHORITY | Odoo Stock is physical quantity authority; Tire placement never writes stock. |
| Purchase integration | KEEP_NAMED_AUTHORITY | serialize only already-received Purchase quantities; no re-receipt. |
| Cost/km and remaining-life KPI | IMPLEMENT | Tire computed lifecycle metrics + event pivot/graph analysis. |
| Label barcode/QR intent | IMPLEMENT_AS_BARCODE | printable QWeb Tire Barcode Label. |
| Repair integration intent | DEFER_WITH_CONTRACT | `fleetone_repair` is #22 and cannot be a #19 dependency. |
| Reporting integration intent | DEFER_WITH_CONTRACT | reporting is later #36; Tire exposes stable data and native QWeb/analytics now. |
| Legacy `_sql_constraints` | REWRITE | only Odoo 19 `models.Constraint` declarations. |

