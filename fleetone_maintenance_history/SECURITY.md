# FleetOne Maintenance History Security

## Role model

- **Maintenance History Viewer** - read-only access to history header/detail snapshots; inherits Workshop Viewer so source navigation remains coherent.
- **Maintenance History Analyst** - Viewer plus Quick Review, saved filters, analysis, and bulk printing.
- **Maintenance History Auditor** - Viewer plus FleetOne audit capability.
- **Maintenance History Manager** - Analyst + Auditor + FleetOne Manager; can run controlled snapshot reconciliation and settings actions.
- **Maintenance History Administrator** - Manager plus FleetOne Administrator foundation rights.

## Protected read model

`fleetone.maintenance.history` and its Job/Labor/Part child snapshots deny manual `create`, `write`, and `unlink` in Python even if an ACL is accidentally widened later. Only the internal owner token used by the synchronization service may mutate these rows.

This design prevents a UI change, CSV import, RPC call, or accidental ACL edit from turning Maintenance History into an alternate Repair transaction engine.

## Source ownership

- Repair Order lifecycle and costs remain owned by `fleetone_repair`.
- Workshop planning/execution remains owned by `fleetone_workshop`.
- Maintenance History only mirrors those sources for fast historical review and reporting.

## Multi-company

Record rules restrict history header and all history detail rows to `company_ids`. Saved filters are restricted to the current user's records and allowed companies; Maintenance History Managers receive an additional allowed-company manager scope.

## Public / portal access

No public controller is created. The original generated controller examples were commented scaffold only and remain intentionally disabled. No portal/public ACL is granted to history models.

