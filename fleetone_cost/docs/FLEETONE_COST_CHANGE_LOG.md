# FleetOne Cost — Change Log

## 19.0.2.0.2 — Runtime correction 2026-08-14

- Replaced invalid settings action target `inline` with Odoo 19 target `current`.
- Added source regression validation for `ir.actions.act_window.target`.
- No FleetOne Cost business feature was removed.
- Windows Odoo install retry remains pending.


## 19.0.2.0.1 — Runtime correction 2026-08-14

- Removed the plain-Python action-security helper from Odoo ORM class bases.
- Preserved the same authorization method contracts with module-level helpers.
- Added an ORM base-layout regression gate.
- Windows install retry remains pending.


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

