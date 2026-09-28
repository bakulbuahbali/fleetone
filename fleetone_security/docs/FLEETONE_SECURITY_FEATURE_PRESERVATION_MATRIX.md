
# FleetOne Security — Feature Preservation Matrix

| Original capability | Corrected status | Evidence / treatment |
|---|---|---|
| Security Role | PRESERVED_AND_HARDENED | All original fields/methods retained; Odoo 19 group closure; privilege-escalation guard; professional UI |
| Security Role Line | PRESERVED_AND_HARDENED | Matrix fields/methods retained; backend manager/admin guard; matrix remains metadata, not dynamic ACL engine |
| Access Review | PRESERVED_AND_HARDENED | Fields/methods retained; real Draft/In Progress/Done/Cancelled workflow, sequence, snapshots, completion checks |
| Access Review Line | PRESERVED_AND_HARDENED | Per-user snapshots/recommendations preserved; state actions protected server-side |
| Security Audit Log | PRESERVED_AND_HARDENED | Original data contract retained; normal create/write/unlink blocked; guarded audit service used |
| Audit Mixin | PRESERVED_AND_HARDENED | Original helper contract retained and routed to immutable log service |
| `res.users` security metadata | PRESERVED_AND_HARDENED | Original fields/actions retained; Odoo 19 `group_ids`; policy metadata explicitly distinguished from Odoo authentication |
| `res.company` security policy | PRESERVED_AND_HARDENED | Original fields/actions retained; backend Security Admin checks; UI restricted to Odoo Settings Administrator for company-wide policy |
| `res.partner` KYC/portal/risk metadata | PRESERVED_AND_HARDENED | Original fields/actions retained; backend manager authorization added |
| `fleet.vehicle` sensitive/clearance metadata | PRESERVED_AND_HARDENED | Original fields/helpers retained; no-allowlist clearance is fail-closed for ordinary users; backend mutation guard added |
| Sensitive service-log audit | PRESERVED_AND_HARDENED | Original `write()` audit intent retained |
| Sensitive contract-log audit | PRESERVED_AND_HARDENED | Original `write()` audit intent retained |
| Original admin ACL IDs | PRESERVED | All 5 IDs retained; explicit custom-role ACLs added |
| Original portal/public security rule IDs | PRESERVED_AND_HARDENED | IDs retained with deny domains; no portal/public ACL grants |
| Original security category XML IDs | PRESERVED_COMPATIBLY | Fresh-install post-init aliases point historical IDs to Base-owned canonical categories; duplicate FleetOne root avoided |
| Original views/actions/menu IDs | PRESERVED_AND_HARDENED | IDs retained and canonicalized; duplicate role-view definitions consolidated into one loaded source |
| Legacy role unique constraint | PRESERVED_AND_HARDENED | `models.Constraint` with same invariant/message |
| Legacy access-review unique constraint | PRESERVED_AND_HARDENED | `models.Constraint` with same invariant/message |
| 2FA / password-reset / lock policy fields | PRESERVED_WITH_EXPLICIT_BOUNDARY | Metadata retained; no false claim that booleans replace Odoo authentication/session modules |

`docs/FLEETONE_SECURITY_ORIGINAL_ACTIVE_INVENTORY.json` is the machine-readable fail-closed structural baseline.

