# FleetOne License — Security Model

## Roles

- **Vehicle License User** — read regulatory evidence in allowed companies.
- **Vehicle License Officer** — create and maintain Unit licenses/permits and
  perform controlled operational lifecycle actions.
- **Vehicle License Auditor** — read evidence without mutation.
- **Vehicle License Manager** — governs Permit Types, cancellation, archive and
  destructive operations.

Each role implies the corresponding predecessor License/Certification role so
the canonical addon #8 lifecycle backend remains authoritative.

## Backend invariants

UI visibility is never the authorization boundary.

- create/write operations require the Unit License Officer/Manager backend role;
- cancellation, deletion and Permit Type governance require Manager;
- direct lifecycle `state` edits remain blocked by the predecessor lifecycle
  engine;
- Unit and License/Permit Type are immutable after the business record has been
  established;
- employee compatibility evidence is read-only;
- all operational records are isolated by Odoo allowed-company rules;
- no serializable context boolean grants privileged identity mutation.

## Destructive history

Historical regulatory records are archived. Deletion is limited to draft
records without evidence and requires Manager.

