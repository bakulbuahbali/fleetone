
# FleetOne Assignment — Feature Preservation Matrix

| Baseline / predecessor intent | Decision | Corrected implementation |
|---|---|---|
| Assignment #26 in published 40-addon order | KEEP_AND_IMPLEMENT | Canonical `fleetone.assignment` workflow and `fleetone.assignment.line` operational resources. |
| Driver #7 defers detailed Unit–Driver history to #26 | KEEP_AND_HARDEN | Same model identity `fleetone.driver.assignment`; all 15 published fields and all 9 published methods preserved. |
| Driver #7 `is_current` + `state` (`active` / `closed`) semantics | KEEP | Stored computed fields retained; no replacement `status` field. |
| Driver #7 direct current-Driver bridge | KEEP_AND_COMPLETE | Selection/replacement creates/reuses periods; old bridge closes; clear closes period; manual bridge Close/Reopen synchronizes Unit current Driver. |
| Active controlled Assignment ownership | HARDEN | Direct Unit Driver clear, period Close, archive and Reopen fail closed; operator must use Reassign/Close workflow. |
| Driver meter handover fields | KEEP | Start/stop odometer and hour-meter fields retained and populated as operational evidence. |
| Active Tracker bridge `_prepare_assignment_bridge_payload` | KEEP | Preserved exactly and used by Assignment/Tracker navigation without moving Tracker ownership. |
| Historical ACL XML ID `access_fleetone_assignment_fleetone_assignment` | KEEP | Preserved and repointed to the real Assignment User ACL. |
| Assignment header/type/stage/policy/rule/history design | KEEP_AND_HARDEN | Focused persistent models, backend workflow, deterministic rules, immutable history. |
| Quick assign / reassign / close intent | KEEP_AND_HARDEN | Three real transient wizards with explicit validation and governed actions. |
| Customer/partner, department, location, owner, dates, SLA | KEEP_AND_HARDEN | First-class header fields, company checks, metrics, search/list/form UX. |
| Operational billing reference | KEEP_WITH_BOUNDARY | Non-posting rate/estimate only; no invoice, journal, payroll or accounting ownership is pulled into #26. |
| FleetWise Employee ↔ Unit operational relationship | IMPLEMENT | Odoo Many2one identities plus immutable time-bounded Unit–Driver periods. |
| FleetWise Tool Assignment | DEFER_WITH_CONTRACT | Tool Inventory/Tool remain #30/#31; no reverse dependency is introduced. |
| Trip / Payroll / Violation / later reporting | DEFER_WITH_CONTRACT | Stable Assignment/period contracts are provided for #27+ without executable dependency. |
| Tutorial controller/demo/scaffold | REJECT_WITH_REASON | Not business capability; no public route or fake demo architecture is shipped. |
| Digit-prefixed backup files | REJECT | Excluded from corrected package and rejected by validator. |
| Legacy `_sql_constraints` | REWRITE | Odoo 19 `models.Constraint` only. |

