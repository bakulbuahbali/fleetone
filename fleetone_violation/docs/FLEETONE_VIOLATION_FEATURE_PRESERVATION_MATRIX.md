# FleetOne Violation — Feature Preservation Matrix

| Baseline / contract | Decision | Corrected implementation |
|---|---|---|
| Addon #29 in published order | KEEP | Standard Odoo + predecessors #1–#28 only |
| `fleetone.driver.violation` | RECLAIM / KEEP_AND_HARDEN | Same identity; all 11 fields + 8 public methods retained |
| `fleetone.driver.violation.line` | RECLAIM / KEEP_AND_HARDEN | Same identity; all 10 fields + 2 methods retained |
| Original states | KEEP | `draft`, `confirmed`, `paid`, `closed`, `cancelled` remain; enterprise states are additive |
| Unlimited details/event | KEEP_AND_HARDEN | Real One2many detail model, fine/points/settlement evidence |
| Legacy `_sql_constraints` | REWRITE | Odoo 19 `models.Constraint` + Python integrity checks |
| Tracker `_prepare_violation_bridge_payload()` | KEEP | Exact active payload keys retained |
| Folder-design codes/stages/points/appeal/settlement/reminder | KEEP_AND_HARDEN | Implemented as focused owner models/workflows |
| account/journal idea in design doc | DEFER/REJECT HERE | No `account.move`, invoice, journal, salary or payroll posting |
| tutorial public controller/portal | REJECT_WITH_REASON | No proven requirement; unnecessary attack surface |
| tutorial fake model/demo/templates | REJECT_WITH_REASON | Not business capability |
| Trip #27 Violation consumer contract | IMPLEMENT OWNER-SAFE | Optional Trip/Driver/Unit provenance |
| Payroll #28 relationship | IMPLEMENT AS REFERENCE | Payroll Period reference only, never posting |
| digit-prefixed backup files | REJECT | Excluded and statically forbidden |
