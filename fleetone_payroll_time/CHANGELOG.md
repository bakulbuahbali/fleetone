## 19.0.2.3.0 — 13 Oktober 2026

Produktivitas hanya menghitung employee labor dari job completed pada RO Closed. Jam Workshop ditampilkan terpisah dan tidak dijumlahkan kedua kali. Snapshot payroll Closed tetap beku.

Static-only release verification; Odoo registry, upgrade, migrations and Windows workflows require runtime UAT.

# Changelog

## 19.0.2.0.1 — 2026-10-12 — Runtime Cleanliness R1

release validation metadata; release version; unique field labels; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.2.0.0

- Replaced non-functional tutorial scaffold with enterprise Payroll Time implementation.
- Reclaimed Driver #7 `fleetone.driver.time` handoff with all 15 minimum fields and 12 historical methods.
- Added payroll periods, lines, reason codes, immutable productivity snapshots, immutable audit events, controlled import/close/productivity wizards, reports, security, record rules, and predecessor smart navigation.
- Implemented FleetWise Payroll Time versus Repair Labor productivity and Time Tracker reconciliation.
- Preserved active Tracker payroll bridge contract.
- Converted database constraints to Odoo 19 `models.Constraint`.
- Added deterministic source/predecessor/negative guardrails and runtime tests.

