# FleetOne Tool Inventory Security

UI visibility is never authorization. ACLs, company record rules and backend business methods are authoritative.

## Roles

- **Viewer** — read Tool Inventory, configuration and evidence.
- **User** — create/edit governed Tool records, storage movement, inspections, calibrations and draft/in-progress counts.
- **Auditor** — read operational and immutable audit evidence, with FleetOne audit role implication.
- **Manager** — lifecycle authority, lost/recover/retire/reset, physical-count confirmation and category maintenance.
- **Administrator** — Manager plus FleetOne Administrator implication.

## Protected lifecycle

`state`, lost/retirement dates and last-movement/inspection evidence cannot be forged through ordinary RPC/import writes. Posted Tool Movements and Tool Events are immutable. Completed/Cancelled inspection/calibration/count evidence is locked.

## Elevated operations

A narrowly bounded `sudo()` is used only to create addon-owned immutable Movement/Event evidence. The caller must first pass backend Tool role, state, company/location and reason validation. It is not a general authorization bypass.

## Addon #31 boundary

Tool Kit and formal Tool Assignment remain owned by `fleetone_tool` #31. Addon #30 does not create those models, does not hard-depend on them and does not fabricate their relational fields.
