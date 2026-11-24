
# FleetOne Reporting — Downstream Contracts

Reporting is #36 and may not import or depend on later addons. It publishes stable read-only contracts instead.

| Later addon | Contract it may consume |
|---|---|
| `fleetone_dashboard` #37 | Report Catalog metadata, completed Runs/Lines, KPI definitions/snapshots, Tracker Revenue Bridge; Dashboard owns custom cards/OWL visualization |
| `fleetone_integration` #38 | Secured export of completed report/KPI facts through Integration-owned APIs; no direct mutation of Reporting evidence |
| `fleetone_mobile` #39 | Normal secured Reporting actions/read surfaces; backend authorization remains authoritative |
| `fleetone_ai_predictive` #40 | Historical immutable Lines/KPI snapshots as features; AI must not rewrite owner or Reporting evidence |

Stable original bridge contracts remain available on `fleetone.tracker.history`, `fleetone.tracker.unit`, and `fleetone.tracker.rate.report.bridge`.


