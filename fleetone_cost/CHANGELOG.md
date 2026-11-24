## 19.0.2.1.0 — 2026-10-13

Batch correction menggunakan export 20261012-224018. Detail perubahan ada dalam README_BATCH_ID.md pada root paket.

# Changelog

## 19.0.2.0.3 — 2026-10-12 — Runtime Cleanliness R1

release validation metadata; release version; unique field labels; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.2.0.2 — 2026-08-14

- Fixed Odoo 19 install failure caused by invalid
  `ir.actions.act_window.target = inline` in FleetOne Cost Settings.
- Changed that action target to the valid Odoo 19 value `current`.
- Added a deterministic validator gate for window-action target values.
- Preserved all current model, field, method, XML-ID, ACL, security, analytics,
  Cost Code, Service Cost, Contract Cost, and UI contracts.


## 19.0.2.0.1 — 2026-08-14

- Corrected Odoo 19 registry `__bases__ assignment` failure affecting
  `FleetVehicleLogServices` and `FleetVehicleLogContract`.
- Removed the plain Python `FleetOneCostActionSecurity` class from ORM Python
  base lists.
- Preserved both backend authorization methods through module-level helpers and
  model wrappers.
- Added a deterministic regression gate for the same ORM base-layout defect.
- No Cost business field, method, XML ID, ACL ID, workflow, analytics feature,
  or FleetWise scope was removed.


# FleetOne Cost Change Log

## 19.0.2.0.0
- Rebuilt from current active source; excluded all basename `0*` backups.
- Canonicalized Cost Code ownership as an extension of `fleetone_base`.
- Replaced legacy `_sql_constraints` with Odoo 19 `models.Constraint`.
- Migrated stale `fleet.vehicle.cost` UI to native Odoo 19 Service/Contract logs.
- Completed Cost Dimension/Tag/Analytics/settings UI and security.
- Added real smart/action buttons and manual analytics recompute.
- Updated mail-template inline expressions.
- Added tests, guardrail, matrices and deterministic source validation.

