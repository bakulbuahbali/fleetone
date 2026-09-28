
# FleetOne Security — FleetWise V6 Parity Matrix

| FleetWise V6 function | FleetOne Security mapping | Enforcement / UI | Status |
|---|---|---|---|
| Security Group Form — group code | `fleetone.security.role.code` | Role form/list/search | IMPLEMENTED |
| Security Group — companies | `company_id`, `allowed_company_ids`, `is_global` | Company-aware record rules + role scope | IMPLEMENTED |
| Security Group — departments | `allowed_department_ids` | Role scope metadata + downstream contract | IMPLEMENTED FOUNDATION |
| Security Group — locations | `allowed_location_ids` | Role scope metadata + downstream contract | IMPLEMENTED FOUNDATION |
| Security Group — function tabs | `fleetone.security.role.line` | Human-readable matrix; explicit Odoo groups/ACL/rules remain authoritative | IMPLEMENTED |
| ALLOWED | role-line access level + mapped Odoo group | Backend access comes from explicit groups/ACL/rules/method checks | IMPLEMENTED SEMANTIC MAPPING |
| READ ONLY | role-line read-only semantics + Auditor ACLs | Security Auditor is read-only; later domain addons must define their own explicit ACLs/rules | IMPLEMENTED FOUNDATION |
| Security User — user identity/name | standard `res.users` / related partner | Standard Odoo Users form extended with FleetOne policy metadata | IMPLEMENTED |
| Security User — username/password | standard Odoo authentication | FleetOne does not duplicate password storage | ODOO-NATIVE |
| Security User — group code | `fleetone.security.role.user_ids` + role assignment APIs | Role smart button / assigned users / group sync | IMPLEMENTED |
| Transaction user trace | standard Odoo `create_uid`/`write_uid` plus FleetOne audit log where security-sensitive | Immutable audit log UI | IMPLEMENTED / ODOO-NATIVE |
| Periodic access certification | `fleetone.security.access.review` | Real workflow, statusbar, snapshots, review-line actions | ENTERPRISE EXTENSION |
| Security change evidence | `fleetone.security.audit.log` | Read-only list/form/search | ENTERPRISE EXTENSION |

FleetWise V6 is treated as the functional target, not as a requirement to reproduce its SQL Server authentication implementation. Odoo's native identity/authentication framework remains authoritative.

