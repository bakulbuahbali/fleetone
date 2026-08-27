# FleetOne Base Security

FleetOne Base uses backend ACLs, record rules, and method-level authorization. UI hiding is never treated as a security boundary.

## Role model

- **Viewer**: read-only access to the ten Base master tables.
- **User**: read-only Base master configuration plus the normal Odoo Fleet user capability implied by the FleetOne role.
- **Workshop / Finance / Compliance**: specialized foundation roles that currently inherit FleetOne User and are intended for later domain addons to extend without duplicating the Base role model.
- **Manager**: can create and edit Base masters; direct master deletion is denied.
- **Audit Manager**: inherits Manager and can read immutable FleetOne audit logs.
- **Administrator**: inherits FleetOne Manager plus Odoo system settings capability.

## Destructive master maintenance

FleetWise-style deletion is implemented as a controlled **Replace & Delete** workflow. A manager must choose an active replacement of the same master model. The backend moves Many2one references in the same transaction, creates an audit record, and only then deletes the retired source master. A failure rolls back the transaction.

## Global Wizard

Only FleetOne Managers may run it. The target must be a registered `fleetone.*` model. Dynamic method invocation is denied unless the target model explicitly exposes an allowlist hook. This prevents the UI from being used to call arbitrary methods such as `unlink`.

## Multi-company

Base master record rules restrict data to the user's allowed companies plus explicitly shared records (`company_id=False`). Company controls are enforced in backend rules, not only in search domains or views.

## Audit log

`fleetone.audit.log` is created only through an internal guarded context and is immutable through ordinary `create`, `write`, and `unlink` entry points. Audit Manager receives read-only access.
