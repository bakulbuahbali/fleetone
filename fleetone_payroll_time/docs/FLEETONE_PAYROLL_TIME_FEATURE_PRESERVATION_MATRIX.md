# FleetOne Payroll Time — Feature Preservation Matrix

| Source / handoff capability | Decision | Corrected implementation |
|---|---|---|
| Payroll regular & overtime hours | KEEP_AND_HARDEN | Period + payroll line with regular/OT/multiplier/total hours |
| Cost per hour / productivity | KEEP_AND_HARDEN | Estimated payroll cost rate and productivity snapshots |
| Compare Payroll vs RO/WO | KEEP_AND_HARDEN | Canonical `fleetone.repair.labor` comparison; no duplicate repair labor engine |
| Payroll period + lines | KEEP_AND_HARDEN | Draft → Validated → Closed, sign-off, locking, audit |
| Employee smart navigation | KEEP_AND_HARDEN | Driver + HR Employee smart buttons and scoped actions |
| Vehicle smart navigation | KEEP_AND_HARDEN | Unit payroll context action |
| Import CSV/Excel | KEEP_AND_HARDEN | Controlled Draft-only CSV/XLSX wizard |
| Close payroll period | KEEP_AND_HARDEN | Manager close wizard with required sign-off note |
| Productivity report | KEEP_AND_HARDEN | Interactive analysis + QWeb PDF |
| User/Manager/Auditor roles | KEEP_AND_HARDEN | Viewer/User/Auditor/Manager/Admin plus method guards |
| Draft → validated → closed | KEEP_AND_HARDEN | Real backend lifecycle, not decorative statusbar |
| Sick/Vacation/Training reasons | KEEP_AND_HARDEN | Shared reason master and Time Tracker mapping |
| Search/list/kanban/pivot/graph | KEEP_AND_HARDEN | Purpose-specific enterprise views |
| Driver #7 `fleetone.driver.time` | RECLAIM | 15 minimum fields + 12 methods preserved and hardened |
| License Cert #8 Training time handoff | RECLAIM | Owner-token create/update with immutable approved/closed evidence handling |
| Tracker payroll bridge | KEEP_EXACT_CONTRACT | Exact `_prepare_payroll_time_bridge_payload()` keys retained |
| Historical ACL XML ID | KEEP_COMPATIBILITY | Repointed safely to real Payroll Period User ACL |
| Optional Odoo Maintenance request bridge | REJECT_WITH_REASON | FleetOne Repair/Workshop are installed canonical maintenance execution owners; no parallel WO authority |
| Tutorial controller/model/templates/demo | REJECT_WITH_REASON | Comment-only scaffold, no business capability, no public endpoint invented |
| Payslip/payroll accounting engine | DEFER/OUT_OF_SCOPE | #28 stores operational payroll-time reference only; no payroll/accounting posting |
| Traffic violations/payroll deduction | DEFER_WITH_CONTRACT | Named owner #29; no forward dependency |

