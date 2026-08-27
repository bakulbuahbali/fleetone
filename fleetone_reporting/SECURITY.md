# FleetOne Reporting Security

Reporting is intentionally powerful because it aggregates many business domains. Security therefore has two layers: Reporting roles govern the analytical workspace, while predecessor model ACLs remain authoritative for source-record drill-down.

- **Reporting Viewer**: read catalog, runs, analytical evidence, KPI history, schedules, and Tracker reporting bridge.
- **Reporting Analyst**: create/execute runs, use saved filters, export CSV, and refresh the Tracker reporting bridge through normal workflow actions.
- **Reporting Auditor**: read-only evidence role.
- **Reporting Manager**: configure report lifecycle, KPI definitions, schedules, and Tracker reporting opt-in/out.
- **Reporting Administrator**: managerial FleetOne reporting administration; immutable evidence is still backend-protected.

Fixed report adapters use narrowly bounded read-only `sudo()` only after a reporting run has a validated company scope. They copy analytical facts into company-scoped immutable lines. `action_open_source()` never uses `sudo()`: the user must independently have access to the original owner record.

`fleetone.reporting.line`, `fleetone.reporting.kpi.snapshot`, and generated Tracker bridge totals reject direct external writes. Report Run creation rejects forged execution evidence, Catalog/Schedule lifecycle fields are backend-governed, Saved Filter/Schedule/Run relationships are company-validated, and Tracker bridge opt-out/rebuild operations require the proper Reporting role. KPI snapshots are unique per KPI/company/day and immutable once created. UI invisibility is not treated as authorization.
