# FleetOne Reporting — Odoo 19 Community

`fleetone_reporting` is FleetOne addon **#36 of 40**: the governed enterprise reporting layer above operational, governance, alert, and commercial owners and below the dedicated `fleetone_dashboard` visualization layer.

## What this addon owns

- a fixed-code Report Catalog with 33 cross-domain report types;
- governed Report Runs and immutable normalized analytical lines;
- reusable Saved Filters and scheduled report execution;
- fixed KPI definitions and immutable KPI snapshots;
- the historical `fleetone.tracker.rate.report.bridge`, preserved and made idempotent;
- QWeb/PDF summaries and native CSV exports;
- native Odoo List/Form/Search/Pivot/Graph analytical UX.

It **does not** replace the authoritative Unit, Driver, Meter, Inventory, Fuel, Tire, Repair, Workshop, Trip, Contract, Insurance, Compliance, Alert, Purchase, or Accounting owners. It reads their evidence through fixed code-owned adapters. Source drill-down deliberately executes without `sudo()` so predecessor ACLs and record rules remain authoritative.

## Preserved original Reporting contracts

The original active `fleetone_reporting` source published three executable contracts. This corrected addon preserves all of them:

1. `fleetone.tracker.history`: `reporting_bridge_enabled`, `reporting_bucket_date`, `reporting_ready`; `_compute_reporting_bucket_date()`, `_compute_reporting_ready()`, `_prepare_reporting_bridge_payload()`, `action_push_to_reporting_bridge()`.
2. `fleetone.tracker.unit._prepare_reporting_bridge_payload()` with its original nine keys.
3. `fleetone.tracker.rate.report.bridge` with its original model identity, original fields, `_prepare_bridge_vals_from_history()`, and `build_from_tracker_history()`.

The bridge rebuild is now idempotent and role-governed: an existing reporting bucket is recomputed from Tracker owner facts instead of incremented repeatedly. Run creation/lifecycle evidence, Schedule lifecycle, cross-company Unit/Driver/User scopes, and daily KPI snapshot uniqueness are also backend-protected rather than relying on UI visibility.

## Report coverage

Cost, Unit, Component, Driver, Vehicle License, Driver Credential, Documents, Tracker Revenue, Meter, Inventory, Fluid, Fuel, Transfer, Supplies, Purchase, Tire, PM, Tickler, Repair, Workshop, Maintenance History, Recall, Assignment, Trip, Payroll Productivity, Violations, Tools, Vendors, Contracts, Insurance Policy, Insurance Claim, Compliance, and Alerts.

## Deliberate owner boundary

The old design document mentioned a custom OWL/dashboard client action. The authoritative addon order assigns **dashboard visualization to #37 `fleetone_dashboard`**. #36 therefore publishes stable KPI snapshots, report facts, pivot/graph surfaces, and downstream contracts for #37; it does not create a reverse dependency or duplicate Dashboard ownership.

## Runtime acceptance

Static/source validation is not an Odoo registry test. Before production use, execute a real fresh install and upgrade on the target Odoo 19 CE database and run the prepared test suite. See `docs/FLEETONE_REPORTING_RUNTIME_TESTING.md`.
