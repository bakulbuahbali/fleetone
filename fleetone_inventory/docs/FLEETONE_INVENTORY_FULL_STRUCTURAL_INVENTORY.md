# FleetOne Inventory — Full Structural Inventory

## Persistent/abstract model ownership

- `fleetone.inventory.document.mixin` — abstract controlled document lifecycle.
- `fleetone.part` — FleetOne/FleetWise Part profile over `product.product`.
- `fleetone.inventory.bin` — Bin/Shelf.
- `fleetone.inventory.master` — Part/location stocking/replenishment/cost profile.
- `fleetone.inventory.adjustment` and `.line`.
- `fleetone.inventory.quick.receive` and `.line`.
- `fleetone.inventory.return` and `.line`.
- `fleetone.inventory.transaction` — immutable history.

## Standard/predecessor extensions

- `product.product` — Part smart relation + identity bypass guard.
- `stock.location` — FleetOne inventory enablement/code/Bins/profile navigation.
- `stock.move` — `fleetone_part_id` + compatibility alias for Component-owned vehicle relation.
- `stock.picking` — controlled Quick Receive / Return links and Unit context.
- `fleet.vehicle` — Inventory move count/navigation + note only.
- `res.company` — Inventory defaults and low-stock policy.
- `res.config.settings` — Inventory setting exposure.

## Data/security/UI

- five Inventory role groups, company record rules and model ACLs;
- sequences for Adjustment, Quick Receive, Return and Transaction evidence;
- daily low-stock activity cron;
- dedicated List/Search/Form actions for all primary browsed models;
- standalone FleetOne Stock Location UI;
- inherited Unit/settings UI;
- QWeb reports for Low Stock, operational Value Snapshot and Transaction Evidence;
- tagged Odoo test source and deterministic source validator.

Machine-derived final counts are recorded by `scripts/validate_manifest.py` and `docs/SOURCE_STATIC_VALIDATION.txt` after the final tree is complete.

