# Changelog

## 19.0.2.0.0

- Rebuilt `fleetone_dashboard` #37 from the latest supplied FleetOne composite.
- Excluded every digit-prefixed basename as backup and removed tutorial-only public scaffold.
- Preserved the original Tracker Unit Dashboard payload and Tracker Rate Dashboard Bridge.
- Added enterprise Workspaces, fixed-source Tiles, immutable metric snapshots, refresh runs,
  personal saved views, OWL command-center client action, native analytics and exports.
- Integrated Reporting #36 KPI definitions/snapshots, normalized facts, report runs and
  Tracker Revenue Bridge; integrated Alerts #35 triage metrics without changing ownership.
- Added multi-company/backend security, idempotent Tracker dashboard snapshots, governed
  refresh, scheduled refresh and no-sudo drill-down.
- Replaced legacy constraint patterns with Odoo 19 `models.Constraint` where applicable.
- Added Enterprise Development Guardrail Hard Gates 0–15, deterministic validators,
  negative mutation tests and prepared runtime tests.
