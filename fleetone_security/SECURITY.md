
# FleetOne Security — Security Model

FleetOne Security uses defense in depth. UI visibility is convenience; ACLs, record rules, method-level authorization, company scoping, and privilege-escalation checks are the security boundaries.

## Roles

- **Security Auditor** — read-only access to roles, role matrix, access reviews, review lines, and immutable audit logs.
- **Security Manager** — Auditor plus create/write of FleetOne security roles and access reviews; no destructive unlink and no automatic Odoo Settings administration.
- **Security Administrator** — Manager plus controlled deletion/reset and FleetOne security administration; still does not automatically receive `base.group_system`.
- **Odoo Settings Administrator** — remains the separate Odoo system-administration authority.

A FleetOne Security Administrator cannot use a FleetOne role to grant `base.group_system`. That operation requires a real Odoo Settings Administrator/superuser.

## Authentication boundary

Odoo owns login, password hashing, sessions, API keys, MFA modules, signup, and portal authentication. Original FleetOne fields such as 2FA policy, force-password-reset policy, lock metadata, session policy, and login-failure metadata are preserved as policy/audit metadata. The addon does not falsely claim that those fields alone enforce authentication.

## FleetWise-style scope

A FleetOne role supports company, department, and location scope metadata. Company scope is enforced on FleetOne Security-owned records. Department/location metadata is exposed through a stable `get_effective_scope()` contract so later owner addons can enforce their own domain models without Security depending on them.

## Access matrix boundary

`fleetone.security.role.line` is an operator-friendly matrix that can map approved Odoo groups to a role. It does not dynamically manufacture `ir.model.access` or `ir.rule` records. Production enforcement stays explicit and reviewable in module security files and backend methods.

## Audit

`fleetone.security.audit.log` is created through the guarded audit service and is immutable through ordinary create/write/unlink. Maintenance override requires an explicit internal context and should only be used by controlled maintenance code.

## Portal/public

No portal/public ACL is granted for FleetOne Security models. Explicit deny-domain record rules remain as defense in depth.

## Company policy administration

Original company security-policy fields are preserved. Their configuration UI remains restricted to Odoo Settings Administrators because writing company-wide security policy is a broader system-administration operation than ordinary FleetOne Security role management.

