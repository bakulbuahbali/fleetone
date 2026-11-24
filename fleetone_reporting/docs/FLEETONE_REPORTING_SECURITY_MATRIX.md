
# FleetOne Reporting — Security Matrix

| Surface | Viewer | Analyst | Auditor | Manager | Admin | Backend protection |
|---|---:|---:|---:|---:|---:|---|
| Report Catalog read | ✓ | ✓ | ✓ | ✓ | ✓ | company/shared record rule |
| Catalog lifecycle/config | — | — | — | ✓ | ✓ | manager action checks + backend protected state/active |
| Run read | ✓ | ✓ | ✓ | ✓ | ✓ | company rule |
| Create/execute/export run | — | ✓ | — | ✓ | ✓ | Analyst check + company access + create-evidence anti-forgery |
| Analytical Line read | ✓ | ✓ | ✓ | ✓ | ✓ | company rule |
| Analytical Line create/write/delete | — | — | — | — | — | module-private internal evidence token only |
| Saved Filters | read | CRUD | read | CRUD | CRUD | company rule |
| Schedule config/run | read | read | read | CRUD/run | CRUD/run | Manager checks + ACL + protected lifecycle/evidence fields |
| KPI definitions | read | read | read | configure/refresh | configure/refresh | fixed `source_code`; no eval |
| KPI Snapshot mutation | — | — | — | — | — | immutable internal creation; unique KPI/company/day |
| Tracker bridge mutation | — | Analyst refresh | — | Manager/Analyst refresh | Admin refresh | Analyst-authorized rebuild service; generated rows internal-only |
| Tracker bridge opt-out | — | — | — | ✓ | ✓ | Tracker History `write()` backend check |
| Source drill-down | owner ACL decides | owner ACL decides | owner ACL decides | owner ACL decides | owner ACL decides | deliberately non-sudo |

Fixed adapters may use read-only `sudo()` for aggregate extraction only after the run is company-scoped. Run/Saved Filter/Schedule Unit/Driver/User relationships are checked again in backend constraints. A Reporting role does not automatically grant access to the underlying source form.


