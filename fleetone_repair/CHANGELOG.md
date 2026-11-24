

## 19.0.2.3.0 — 13 Oktober 2026

Inside/Outside, lokasi dan vendor tersedia per job. Vendor dapat memakai fixed invoice amount. Biaya part neto mengecualikan Returned/Cancelled, dengan freight, markup, taxability dan serial. Close mencatat actual timestamp/downtime, posting seluruh dimensi meter, serta PM idempotent. Reopen menyiapkan return Stock; reissue memakai line baru. Audit vendor draft dan toggle detail logging diaktifkan.

Static-only release verification; Odoo registry, upgrade, migrations and Windows workflows require runtime UAT.

## 19.0.2.2.1 — 2026-10-12 — Runtime Cleanliness R1

release validation metadata; release version; unique field labels; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.

## 19.0.2.2.0 — FleetWise gap batch 01
- Added structured Unit Standard/Extended warranty review snapshots on Repair Orders.
- Added specific installed Component Registry selection on Repair Jobs with repair-time warranty evaluation and Assembly validation.
- Added scheduled/estimated dates, Unit employee, requestor/reason, alternate/external references, Unit Down and PO reference/value to the RO header.
- Aligned Draft Unit/Open Date editability between UI and backend; changes are blocked after operational evidence exists.
- Added read-only Highway/DOT reference projection from Unit master to Repair Order.
- Added canonical Repair Order document register bridge through fleetone_documents without creating a reverse dependency.
- Added immutable Repair Part warranty-terms/install-meter snapshots plus upgrade migration for existing lines.
- Server-side Repair Job creation now applies Repair Code defaults consistently instead of relying only on onchange.

# Changelog

## 19.0.2.1.1
- Runtime-proven Odoo 19 XML loader correction for `fleetone_repair`.
- Removed BOM/blank prefixes before XML declarations across every active Repair XML file,
  including `security/repair_security.xml`.
- Normalized CSV prefix/header loading and revalidated the complete ACL contract.
- Re-audited Python AST, XML parsing, CSV/ACL structure, manifest assets, dependency direction,
  Odoo 19 `<list>` compatibility, security, reports, wizards, and critical Repair business contracts.
- Preserved FleetWise Repair Order General Information, Repair Codes, Labor/Vendor, Parts,
  Close/Reopen, Assembly/Cost Code defaults, Standard Hours, tire-procedure context, warranty
  warning evidence, Due PM/Tickler, Stock transactions, Meter posting and immutable update evidence.
- Windows Odoo runtime upgrade remains pending until this exact package upgrades successfully.


# Changelog

## 19.0.2.1.0
- Added Assembly-aware Repair Jobs and evidence-based Part warranty warning/navigation.


# Changelog

## 19.0.2.0.0
- Direct Full Addon Build for FleetOne Repair #22.
- Digit-prefixed backup basenames excluded.
- Tutorial scaffold replaced by real Repair Order owner engine.
- Shared predecessor authorities reused; zero duplicate Repair/Cost/Part/Vendor master engines.
- Odoo 19 `models.Constraint`; zero legacy `_sql_constraints`.
- Enterprise UI, security, reports, tests and hard-gate evidence added.
- Codex not executed.

### Final source-hardening pass
- Reused FleetOne Base RO defaults instead of duplicating System Control fields.
- Added Driver mechanic/rate bridge and Meter posting integration.
- Added valid Pending Issue/Pending Return part states and pending-stock cancellation guards.
- Tax calculation now honors Labor/Parts applicability and tax-inclusive semantics.
- PM/Tickler completion is limited to completed linked Repair Jobs.
- Added standalone Labor and Repair Part enterprise Search/List/Form surfaces.
- Expanded printed RO to all four FleetWise work areas.

- Repair consumption destination is now backend-validated as an active Odoo Inventory/Loss location with company coherence.
- Final docs expanded for Base/Driver/Meter/Inventory/PM/Tickler owner reuse, standalone Labor/Part UX and downstream boundaries.


