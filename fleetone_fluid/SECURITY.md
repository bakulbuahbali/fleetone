
# FleetOne Fluid Security

## Roles

- **Fluid Viewer** — read Fluid Types, Tickets and Recovery evidence.
- **Fluid User** — enter, validate, tag and post Fluid Tickets; necessarily implies Inventory User and Meter User because the posting workflow calls those predecessor-owned services.
- **Fluid Auditor** — read-only operational evidence review.
- **Fluid Manager** — Fluid Type policy, recovery, controlled void/reversal and exceptional note maintenance.
- **Fluid Administrator** — Fluid configuration administration; posted operational evidence remains protected by backend workflow rules.

## Backend authority

View `readonly`, `invisible`, button visibility and menu groups are usability controls only. Python methods enforce lifecycle state, posting evidence, stock-link ownership, immutable recovery evidence and manager-only void/reversal.

`_FLUID_LIFECYCLE_TOKEN`, `_FLUID_STOCK_LINK_TOKEN` and `_FLUID_RECOVERY_TOKEN` are Python object capabilities. JSON/RPC clients cannot serialize the same object identity. They supplement—not replace—Odoo ACLs and record rules.

## Multi-company

Fluid Type supports company-specific or shared rows. Fluid Ticket and Recovery evidence are company-owned. Record rules enforce allowed-company scope. Business constraints also reject cross-company Unit, Component, Inventory location and Cost Code relations.

## Cross-domain rights

Fluid roles do **not** automatically imply FleetOne Documents roles. Document smart/body buttons are groups-gated and the ticket document-count compute fails closed when Document read access is unavailable.

