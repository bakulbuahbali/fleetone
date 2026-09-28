# Changelog

## 19.0.2.0.0 — Full Corrected Addon

- Rebuilt addon #9 from the active supplied FleetOne source.
- Excluded every backup/history file whose basename begins with digit `0`.
- Reused the canonical `fleetone.license.type` moved early to addon #8.
- Reclaimed `fleetone.vehicle.license`, `fleetone.permit`, and the vehicle
  licensing extension handed off by addon #8.
- Reconciled the original `fleetone.unit.license` as the shared Unit document
  master with Vehicle License / Permit specializations.
- Converted the overlapping `fleetone.employee.license` into a read-only
  compatibility index over canonical addon #8 evidence.
- Replaced legacy `_sql_constraints` with Odoo 19 constraints / Python
  validations.
- Added backend lifecycle and identity guards, multi-company security, renewal
  wizard, scheduled expiry processing and enterprise-grade UI.
- Added deterministic validation and prepared Odoo tests.

