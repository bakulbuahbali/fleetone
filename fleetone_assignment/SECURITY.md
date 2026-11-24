
# FleetOne Assignment Security

UI visibility is never treated as authorization. ACLs, record rules and backend
workflow methods are authoritative.

## Roles

- **Assignment Viewer** — read operational assignments, lines and histories.
- **Assignment User** — create/update Draft operational work and use bounded
  quick-assignment tools.
- **Assignment Auditor** — read all Assignment evidence visible to allowed
  companies; no mutation.
- **Assignment Manager** — approve/start/hold/resume/reassign/close/cancel and
  maintain Assignment configuration.
- **Assignment Administrator** — Assignment Manager plus FleetOne Administrator.

## Backend workflow boundary

`state`, actual lifecycle timestamps, immutable event history, Unit–Driver
period closures and parent/line terminal transitions are not writable through
ordinary RPC/import. Controlled actions use a module-private `object()` token
that cannot be serialized by a client.

A narrowly bounded `sudo()` is used only when an Assignment workflow must
synchronize the canonical Unit's current Driver or create immutable internal
evidence. The method first re-validates company, Driver eligibility, policy and
target identity; the elevated recordset writes only the intended bridge/evidence
fields.

## Multi-company

Assignment, line, event and Unit–Driver period records are restricted to
`company_ids`. Setup masters may be shared (`company_id=False`) or belong to an
allowed company.

## Delete policy

Assignments may be deleted only while Draft and only when they have no lifecycle
evidence. Immutable histories cannot be deleted. Setup masters should normally
be archived; deletion is manager-only and rejected once referenced.

