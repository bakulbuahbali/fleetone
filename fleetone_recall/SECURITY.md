# FleetOne Recall Security

UI visibility is never the security boundary. Recall authorization is enforced by ACLs, record rules, and backend methods.

## Roles

- **Recall Viewer** — read campaigns, Unit lines and audit events; inherits required read roles for Repair, Tickler and Maintenance History.
- **Recall User** — create/update campaigns and Unit selection, generate actions; inherits canonical Repair User and Tickler User so generated operations pass predecessor authorization without `sudo()`.
- **Recall Auditor** — read-only operational evidence plus FleetOne audit capability.
- **Recall Manager** — Recall User + Auditor; may skip Units, close/cancel campaigns, and delete only safely deletable Draft/Cancelled records.
- **Recall Administrator** — Manager plus FleetOne Administrator.

## Backend hardening

Campaign and Unit lifecycle fields cannot be freely written. Repair/Tickler recall-origin fields cannot be created or edited directly through ordinary RPC/import. The Recall generation workflow marks origin creation with an unforgeable in-process object token; the canonical Repair/Tickler owner still performs its own authorization and validation.

`fleetone.recall.event` is immutable. Event creation is allowed only from controlled Recall workflow methods through the same process-local token and a narrowly-scoped `sudo()` used for evidence creation only.

## Multi-company

Campaigns, Unit lines and Recall events are limited to allowed companies by record rules. Selection and generated actions are revalidated server-side for campaign/company/model/manufacturer consistency.

## Destructive behavior

Operational campaigns with generated Repair/Tickler/Maintenance History evidence cannot be deleted. Unit lines can be removed only while the campaign is Draft and before any action exists. Historical audit events cannot be edited or deleted through ordinary ORM access.

