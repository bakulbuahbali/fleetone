
## 19.0.2.3.0 — 13 Oktober 2026

License dan Permit dibaca sekali dari parent fleetone.unit.license; credential mencakup Medical. Scope expiry memakai tanggal akhir report. Laporan Repair/Maintenance berisi fact per job dengan filter kode, departemen dan lokasi serta alokasi tax.

Static-only release verification; Odoo registry, upgrade, migrations and Windows workflows require runtime UAT.

# 19.0.2.0.3

## 19.0.2.0.4 — 2026-10-12 — Runtime Cleanliness R1

release validation metadata; release version; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.

- Closed L7 Vehicle License expiry reporting runtime defect proven on 2026-09-28.
- `fleetone.vehicle.license.expiry_date` remains the canonical expiry-period/due-date semantic, but is no longer sent to SQL ORDER BY on the delegated `_inherits` child model.
- Vehicle License now searches with stored child order (`unit_license_id, id`) and applies deterministic bounded in-memory expiry sorting.
- Added `_sort_live_date_records()` owner helper and mutation guards for delegated/live date ordering, live-sort loss, and expiry-period loss.
- Rebased predecessor validation to the latest authoritative FleetOne composite supplied on 2026-09-28.

# Changelog

## 19.0.2.0.2
- Closed the L2 PM Due runtime defect where live/non-stored `fleetone.vehicle.pm.schedule.next_due_date` was used in SQL ORDER BY.
- PM Due now uses stored deterministic owner fields for SQL ordering while still reading live due-date/status evidence after the bounded search.
- Added runtime guards for every Reporting source SQL domain and ORDER BY field. SQL domains permit only stored fields or explicit search adapters; SQL ordering requires stored fields.
- Audited the 33 fixed report adapters as one family and preserved all report types.
- Closed the same-family latent KPI defect: Tire Attention evaluates live `fleetone.tire.condition_state` on a company-scoped recordset instead of sending it to SQL.
- Preserved v19.0.2.0.1 typed relation projection and per-run savepoint recovery.

## 19.0.2.0.1
- Fixed runtime-proven Fuel reporting FK failure by replacing raw numeric Many2one projection with typed comodel-aware relation resolvers.
- Added canonical `hr.employee` -> `fleetone.driver.employee_id` bridge for normalized Driver evidence.
- Audited Vehicle/Driver/Partner relation projection across all 33 report adapters.
- Added normalized relation target preflight before analytical-line INSERT.
- Wrapped each Reporting Run payload in a database savepoint so SQL/constraint errors rollback bounded work and can still persist governed Failed evidence.
- Hardened deterministic source and negative guardrails for relation typing and transaction recovery.
- Runtime evidence SHA-256 `53b61bd1f8024140b0a492b276ad5b4b0d8c583a3e7885395b3b19cdf7816dc3`; technical composite `6cc39a7f05e814c9cd6a255b9e8dffc0eb6655f38718e30a9f7113cfc8241f92`.

# Changelog

## 19.0.2.0.0

- Direct Full Addon Build for Odoo 19 Community.
- Preserved all active original Tracker Reporting bridge contracts and historical ACL external ID.
- Replaced tutorial/scaffold-only Reporting surface with governed report catalog, executions, immutable analytical facts, saved filters, schedules, fixed KPIs, PDF and CSV output.
- Added 33 fixed cross-domain adapters spanning predecessor FleetOne domains through #35.
- Hardened Tracker Rate Reporting Bridge to authorized idempotent recomputation and added actual-revenue variance aggregation from the Contract-owned bridge.
- Hardened Report Run creation evidence, Report/Schedule lifecycle fields, cross-company Unit/Driver/User relationships, KPI daily snapshot idempotency, and Tracker bridge opt-out/rebuild authorization at the backend.
- Added professional List/Form/Search/Pivot/Graph UX and contextual action/smart/body/One2many buttons.
- Added Odoo 19 `models.Constraint` usage; no legacy `_sql_constraints`.
- Added Enterprise Development Guardrail Hard Gates 0–15, source/predecessor/negative validators, and runtime tests.
- Kept dedicated custom Dashboard ownership for #37 `fleetone_dashboard`; no later-addon dependency introduced.


