
# FleetOne Reporting — Enterprise Completeness Matrix

| Capability | Source status | Runtime proof required |
|---|---|---|
| Project identity / order #36 / dependency direction | Implemented | confirm manifest install chain |
| Original Reporting bridge preservation | Implemented | payload/method runtime assertions |
| 33 fixed report domains | Implemented | execute representative rows for every adapter |
| Arbitrary dynamic execution prohibited | Implemented | negative security/static check |
| Company-scoped aggregation | Implemented | two-company runtime tests |
| Secured source drill-down | Implemented | ordinary user source ACL negative test |
| Report lifecycle and execution evidence anti-forgery | Implemented | workflow + direct create/write bypass runtime tests |
| Immutable normalized analytical lines | Implemented | RPC/write/unlink negative tests |
| Saved filters | Implemented | create/reuse runtime test |
| Scheduling + company/lifecycle guards | Implemented | cron, company-scope and direct-state-bypass runtime tests |
| 15 fixed KPI sources | Implemented | snapshot values against fixture facts |
| Immutable/idempotent KPI snapshots | Implemented; one KPI/company/day | negative mutation + repeated-refresh runtime test |
| Tracker bridge authorization + idempotency | Implemented | unauthorized rebuild negative test + repeated push produces identical totals |
| Actual vs expected tracker revenue | Implemented | Contract bridge integration test |
| Search views 8/8 | Implemented | view compilation |
| Enterprise list/form UX 8/8 | Implemented | view compilation/manual UX smoke |
| Pivot/Graph analytics | Implemented | view compilation/read-group smoke |
| QWeb/PDF | Implemented | real report rendering |
| CSV export | Implemented | attachment/download smoke |
| Dashboard handoff to #37 | Documented stable contract | consume from Dashboard when #37 is built |
| Database identifier / Many2many safety | Implemented | registry/DB schema smoke |
| Odoo 19 constraint pattern | Implemented | install/upgrade schema smoke |
| Hard Gates 0–15 | Documented and validator-backed | runtime gates still pending |

**Move-ready:** NO until all runtime-required rows are proven on the target Odoo 19 environment.


