# FleetOne AI Predictive — Odoo 19 Community

`fleetone_ai_predictive` is addon **#40**, the final FleetOne layer. It consumes governed evidence from #1–#39 and never moves ownership of Unit, Component, Meter, Fuel, Fluid, Tire, PM, Repair, Trip, Alerts, Reporting, Dashboard, Integration, or Mobile records.

The first production-safe engine is deliberately **interpretable**: immutable Feature Snapshots, Dataset versions, versioned Model Profiles, Calibration/Training evidence, Scoring Runs, per-Unit Predictions, transparent Forecasts, Monitoring and feature-contribution Explanations. No `scikit-learn`, `pandas`, `numpy`, arbitrary Python, `safe_eval`, or uploaded model artifact is required to install the addon.

The original active Tracker Unit method `_prepare_ai_predictive_bridge_payload()` and all nine keys are preserved exactly. Digit-prefixed files are excluded as backups and the historical ACL XML ID is retained.

Source/static validation is separate from Windows Odoo runtime acceptance.

## Odoo 19 security hierarchy

AI groups use `res.groups.privilege` and `privilege_id`; legacy `category_id` on `res.groups` is forbidden and validator-enforced.

## Runtime view contract

All AI-owned and transient views are statically checked against their model field declarations. Unknown field references, including Search View fields/domains/group-by targets, fail the Enterprise Guardrail before Odoo runtime.
