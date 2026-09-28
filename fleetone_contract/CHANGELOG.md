# Changelog

## 19.0.2.0.0

- Direct Full Corrected Build for FleetOne addon #32 on Odoo 19 CE.
- Excluded every basename beginning with a digit as user-declared backup.
- Replaced scaffold-only Contract source with an enterprise Contract engine.
- Preserved Tracker Contract bridge fields/methods/payload semantics and added
  formal Primary Contract matching.
- Preserved predecessor ownership of `fleetone.vendor.contract`; added an
  explicit Enterprise Contract bridge instead of duplicate ownership.
- Added Contract Type, Stage, Scope/Commercial Line, Unit Coverage and immutable
  Event models.
- Added lifecycle, renewal, closure/cancellation and mass Unit coverage wizards.
- Added FleetWise Contract Code parity and integrations to Vehicle, Partner,
  Tracker, Assignment, Trip, Repair, Tool Kit/Assignment and Purchase Order.
- Added professional Search/List/Form/Kanban/Calendar/Pivot/Graph UI, statusbar,
  smart buttons, body actions and One2many row actions.
- Added QWeb reports, notice cron/activity, security, Hard Gate 0–15 docs,
  deterministic validators and prepared runtime tests.

