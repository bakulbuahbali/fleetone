
# FleetOne Security — Full Structural Inventory

## Baseline rule

Inventory source is the original active `fleetone_security`. Any file whose basename starts with character `0` is excluded as user backup material.

## Original active totals

- Active files: **29**
- Model identities/extensions (union of field/method owners): **12**
- Odoo field declarations: **144**
- Methods/functions on model classes: **69**
- XML IDs: **49**
- ACL CSV IDs: **5**
- Legacy `_sql_constraints` declarations: **2**

Machine-readable detail is in `FLEETONE_SECURITY_ORIGINAL_ACTIVE_INVENTORY.json`.

## Original model/extension identities

| Identity | Original responsibility |
|---|---|
| `fleetone.security.role` | FleetOne role definition, Odoo group bundle, company scope, user assignment |
| `fleetone.security.role.line` | Access/matrix metadata and group synchronization |
| `fleetone.security.access.review` | Access review header/workflow |
| `fleetone.security.access.review.line` | Per-user access review result |
| `fleetone.security.audit.log` | Security audit evidence |
| `fleetone.security.audit.mixin` | Shared security event logging helper |
| `res.users` | Security policy/access review/lock metadata |
| `res.company` | FleetOne security policy/system-control metadata |
| `res.partner` | KYC/portal/risk security metadata |
| `fleet.vehicle` + audit mixin | Sensitive-asset/clearance metadata and helper |
| `fleet.vehicle.log.services` + audit mixin | Sensitive vehicle service-change audit |
| `fleet.vehicle.log.contract` + audit mixin | Sensitive vehicle contract-change audit |

## Legacy constraints replaced

1. `fleetone.security.role.code` unique — original message: **Technical Code must be unique.**
2. `fleetone.security.access.review.code` unique — original message: **Reference must be unique.**

Both are implemented with Odoo 19 `models.Constraint` in the corrected source.

## Original ACL IDs preserved

- `access_fleetone_security_role_admin`
- `access_fleetone_security_role_line_admin`
- `access_fleetone_security_access_review_admin`
- `access_fleetone_security_access_review_line_admin`
- `access_fleetone_security_audit_log_admin`

Additional explicit ACLs are additive hardening for FleetOne Auditor / Security Manager / Security Administrator.

## Preservation interpretation

Structural identity is compared by actual Odoo model/extension ownership, not Python class-name spelling. A model extension may be consolidated or wrapped for backend authorization as long as its original fields/method contracts remain present and compatible.

