# Changelog

## 19.0.2.0.0

- Rebuilt `fleetone_meter` as addon #12 from the active FleetOne export.
- Excluded all basenames beginning with digit `0`.
- Restored Vehicle handoff identities `fleetone.vehicle.meter`,
  `fleetone.vehicle.meter.line`, and `fleetone.wiz.create.new.meter`.
- Converted all database constraints to Odoo 19 `models.Constraint`.
- Added physical reading versus continuity-adjusted lifetime reading.
- Added controlled Draft/Posted/Void reading workflow and protected evidence.
- Added atomic meter replacement and persistent replacement audit evidence.
- Added Recover/Recalculate and Close Gap workflows.
- Completed Tracker transfer/history meter bridge.
- Added native Odoo `fleet.vehicle.odometer` synchronization for distance meters.
- Added FleetOne Documents evidence bridge.
- Added professional form/list/search views, smart buttons, statusbars, One2many actions,
  company settings, security roles/rules, tests, validator, and enterprise evidence docs.

