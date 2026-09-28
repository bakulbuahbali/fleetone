
# FleetOne Fluid — Full Structural Inventory

## Persistent models owned by #14

1. `fleetone.fluid.type` — non-fuel Fluid Type/configuration master.
2. `fleetone.fluid.ticket` — canonical Fluid Ticket, Posted history and lifecycle evidence.
3. `fleetone.fluid.recovery.run` — immutable Recover Fluid Tickets audit evidence.

## Transient models

1. `fleetone.fluid.post.wizard` — Post Tagged Tickets.
2. `fleetone.fluid.recover.wizard` — sequential recover/recalculate.
3. `fleetone.fluid.void.wizard` — manager reason/correction operation.

## Predecessor/standard extensions

- `fleet.vehicle` — Fluid history/count/attention navigation.
- `fleetone.component.registry` — component Fluid history/count.
- `stock.picking` — protected Fluid issue/reversal linkage.
- `stock.move` — protected Fluid move linkage, reusing Component's canonical `fleetone_vehicle_id` and Inventory's `fleetone_part_id`.
- `fleetone.inventory.transaction` — adds transaction type `fluid` only; ledger ownership remains #13.
- `fleetone.document.type` — adds `applies_to=fluid`.
- `fleetone.document` — adds Fluid scope/target and typed `fluid_ticket_id`.
- `mail.activity` — extends Documents scope metadata with `fluid`.
- `res.company` — Fluid policy/defaults.
- `res.config.settings` — editable settings bridge.

## Data / security / UI

- five Fluid roles under a dedicated Odoo 19 privilege;
- company record rules on Fluid Type/Ticket/Recovery;
- explicit ACLs and preserved legacy ACL XML ID;
- Fluid Ticket and Recovery sequences;
- non-fuel Fluid Type seeds;
- Fluid review activity type and daily pending-review cron;
- standalone Type/Ticket/Recovery List/Form/Search views;
- Posted read-mostly list, pivot and graph analysis;
- Unit, Component, Stock, Documents and Settings inherited views;
- Post/Recover/Void modal wizards;
- QWeb Fluid Ticket report;
- tagged Odoo regression test source;
- deterministic source/static validator and evidence documentation.

Machine-derived final counts are written by `scripts/validate_manifest.py` and `docs/SOURCE_STATIC_VALIDATION.txt` after final packaging checks.

