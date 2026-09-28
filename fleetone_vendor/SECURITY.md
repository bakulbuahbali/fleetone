
# FleetOne Vendor Security

FleetOne Vendor treats ACLs, record rules, and backend method checks as the
security boundary.  Button visibility is only a usability aid.

## Role behavior

- **FleetOne Viewer** — read-only Vendor domain access.
- **FleetOne User** — reads vendor/master/contract data; may create operational
  service ratings and append Vendor History; cannot maintain vendor masters,
  contracts, or destructive records.
- **FleetOne Manager** — maintains vendor masters, coverage, commercial
  references, contracts and lifecycle/governance actions.  Destructive delete
  of core vendor/business-history masters is intentionally not granted by ACL.
- **FleetOne Administrator** inherits FleetOne Manager through Base.

No Vendor ACL is granted to public or portal users, and generic
`base.group_user` is not used as a Vendor permission grant.

## Multi-company

Persistent Vendor-domain records are restricted to `company_ids`.  Child
objects use their own `company_id` or parent-company relation.  Backend
constraints additionally reject cross-company Vendor/Price Level/Terms/Tax
Profile/Contract/Coverage/Rating/History combinations.

## Protected workflows

Vendor compliance, contract lifecycle, and service-rating approve/reject
actions are backend protected.  Confirmed Vendor History is append-oriented and
cannot be deleted through normal user entry points.

## Integration helper boundary

The original generic integration helper writes synchronization metadata.  Its
public write helpers now require FleetOne Manager unless called through the
explicit `fleetone_integration_internal` controlled context (or superuser).
This prevents a read-only user from using an RPC-exposed public helper to write
with `sudo()`.

## Accounting boundary

FleetOne Terms and Tax references can link to Odoo accounting masters.
`account.payment.term`, `account.tax`, and `account.fiscal.position` remain the
authoritative transaction/accounting objects; FleetOne Vendor does not create a
parallel ledger or posting engine.

