
# FleetOne Reporting Security — 19.0.2.0.3

The delegated-date correction does not widen sudo, ACL, record rules, company scope, or dynamic model access. Vehicle License records are still obtained by the fixed owner adapter through the existing bounded company/date filters. Only final ordering of the fetched recordset evaluates the live/delegated expiry value in Python.

# FleetOne Reporting Security

## 19.0.2.0.2 — query-contract safety

Reporting now fails closed before ORM SQL compilation when a fixed adapter domain targets a live/non-stored field without a search adapter, or when ORDER BY targets any non-stored field. Live computed evidence is evaluated only after a bounded, company-scoped owner search. This does not widen sudo authority or mutate predecessor lifecycle data.

## 19.0.2.0.1 relation-integrity hardening
Normalized Reporting foreign keys are never populated from an untyped numeric Many2one ID. Driver evidence is resolved by comodel and HR Employee sources bridge only through the canonical FleetOne Driver `employee_id` relation. Missing/ambiguous bridges are not guessed. Existing normalized targets are also rejected when they belong to another company; global Partners remain allowed where source semantics permit. SQL/constraint failures are isolated in a savepoint so the owning run can retain accurate Failed evidence without widening privileges.

# FleetOne Reporting Security

Reporting is intentionally powerful because it aggregates many business domains. Security therefore has two layers: Reporting roles govern the analytical workspace, while predecessor model ACLs remain authoritative for source-record drill-down.

- **Reporting Viewer**: read catalog, runs, analytical evidence, KPI history, schedules, and Tracker reporting bridge.
- **Reporting Analyst**: create/execute runs, use saved filters, export CSV, and refresh the Tracker reporting bridge through normal workflow actions.
- **Reporting Auditor**: read-only evidence role.
- **Reporting Manager**: configure report lifecycle, KPI definitions, schedules, and Tracker reporting opt-in/out.
- **Reporting Administrator**: managerial FleetOne reporting administration; immutable evidence is still backend-protected.

Fixed report adapters use narrowly bounded read-only `sudo()` only after a reporting run has a validated company scope. They copy analytical facts into company-scoped immutable lines. `action_open_source()` never uses `sudo()`: the user must independently have access to the original owner record.

`fleetone.reporting.line`, `fleetone.reporting.kpi.snapshot`, and generated Tracker bridge totals reject direct external writes. Report Run creation rejects forged execution evidence, Catalog/Schedule lifecycle fields are backend-governed, Saved Filter/Schedule/Run relationships are company-validated, and Tracker bridge opt-out/rebuild operations require the proper Reporting role. KPI snapshots are unique per KPI/company/day and immutable once created. UI invisibility is not treated as authorization.


