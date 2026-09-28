# FleetOne Alerts — Enterprise Completeness Matrix

| Capability | Source result | Runtime status |
|---|---|---|
| Addon #35 identity / #1–#34 dependency direction | PASS | Pending install |
| Tracker History fields/method/payload preservation | PASS | Pending runtime |
| Tracker Unit payload preservation | PASS | Pending runtime |
| Historical ACL XML ID preservation | PASS | Pending security load |
| 22 explicit whitelisted source adapters + complete default catalog | PASS | Pending source-record smoke |
| Compliance #34 Certificate-expiry downstream handoff | PASS | Pending certificate source smoke |
| No arbitrary `safe_eval` / dynamic domain engine | PASS | Pending security review |
| Dedupe + occurrence update | PASS | Pending runtime |
| Cooldown / throttling | PASS | Pending runtime |
| Auto-resolution when source clears | PASS | Pending runtime |
| In-app / Activity / Email delivery evidence | PASS | Pending mail/activity runtime |
| Subscription severity/Unit/Driver scoping | PASS | Pending runtime |
| Protected Open→Acknowledged→Resolved/Dismissed workflow | PASS | Pending runtime |
| Rule Execution evidence | PASS | Pending scheduler runtime |
| Manual/daily Digest evidence | PASS | Pending scheduler runtime |
| Settings have real consumers | PASS | Pending Settings runtime |
| Professional Search/List/Form on all owned persistent models | PASS | Pending view compilation |
| Kanban/Calendar/Pivot/Graph where justified | PASS | Pending view compilation |
| Statusbar/action/smart/body/O2M buttons | PASS | Pending UI runtime |
| Predecessor smart navigation | PASS | Pending inherited-view load |
| Multi-company ACL/rules + Rule/Event/recipient/evidence backend guards | PASS | Pending role tests |
| Tracker alert-bridge opt-out requires Alerts Manager | PASS | Pending permission test |
| Odoo 19 `models.Constraint`; no `_sql_constraints` | PASS | Pending DB schema load |
| PostgreSQL identifier safety | PASS | Pending DB schema load |
| QWeb Alert Brief + Digest reports | PASS | Pending render |
| Digit-prefixed backup exclusion | PASS | n/a |
| Prepared Odoo runtime tests | 72 methods prepared | **NOT EXECUTED here** |
| Windows fresh install / upgrade | Source ready | **NOT VALIDATED** |

Source/static PASS is intentionally not equivalent to runtime or production acceptance.

