# FleetOne Tool Security

FleetOne Tool treats backend authorization as authoritative. Button invisibility is UX only and is never relied upon as security.

## Roles

- **Tool Viewer** — read Tool Kits, custody documents, lines and evidence.
- **Tool User** — create/edit governed Draft custody documents, issue/return Tools and use bounded operator wizards.
- **Tool Auditor** — read custody/evidence across allowed companies; no lifecycle mutation.
- **Tool Manager** — configure Tool Kits, govern Missing/Lost handling, cancel Draft custody and manage controlled setup.
- **Tool Administrator** — Tool Manager plus FleetOne administrative scope.

Each #31 role implies the corresponding #30 Tool Inventory role required for delegated serialized-asset lifecycle operations.

## Backend boundaries

`state`, issue/return timestamps, issuer/returner identity, handover evidence, Missing evidence and immutable events are protected from ordinary writes. Controlled methods use a module-private non-serializable context token for internal evidence/lifecycle writes.

#31 does not use `sudo()` as a general authorization bypass. Serialized Tool lifecycle is changed through #30's published hooks/actions after #31 has validated holder, company, line state and custody state.

## Multi-company

Persistent #31 models are company constrained. Tool Kit and Tool Assignment resources must belong to the same company as their Employee/Unit/serialized Tool references. Record rules constrain records to `company_ids`.

## Deletion / evidence

- Tool Assignments may be deleted only while Draft and only before meaningful lifecycle evidence exists.
- Issued/Returned custody is operational evidence and cannot be deleted casually.
- Tool Assignment Events are immutable and non-deletable.
- Serialized Tool history remains owned and retained by #30.
