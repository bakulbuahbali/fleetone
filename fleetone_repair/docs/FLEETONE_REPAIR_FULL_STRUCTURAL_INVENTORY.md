

# FleetOne Repair — Full Structural Inventory

## Authoritative original active baseline

The supplied `fleetone_repair` baseline contains **15 file blocks**. Two basenames begin
with digit `0` (`00__manifest__.py`, `models/00__init__.py`) and are backup material, so
**13 active files** form the preservation baseline. The only active executable Repair ORM
contract is `fleetone.tracker.unit._prepare_repair_bridge_payload()`; its eight payload keys
are preserved exactly. The remaining active scaffold/design files establish meaningful owner
intent but do not contain a finished Repair engine.

Exact preserved bridge keys: `tracker_unit_id`, `vehicle_id`, `company_id`, `status`,
`current_location_id`, `current_location_type`, `current_partner_id`, `history_count`.

## Direct dependencies

Odoo: `base`, `mail`, `web`, `fleet`, `stock`, `hr`. FleetOne predecessors: `fleetone_base`,
`fleetone_vendor`, `fleetone_vehicle`, `fleetone_component`, `fleetone_driver`,
`fleetone_meter`, `fleetone_inventory`, `fleetone_pm`, `fleetone_tickler`. No Core247 and
no addon #23+.

## Final persistent Repair owners

- `fleetone.repair.order` — RO identity, Unit/context, lifecycle, totals, PM/Tickler/Meter links.
- `fleetone.repair.job` — unlimited Repair Code work lines and provenance.
- `fleetone.repair.labor` — mechanic/outside-vendor cost per Job.
- `fleetone.repair.part` — Part request + controlled Stock issue/return lifecycle.
- `fleetone.repair.part.transaction` — immutable RO Part evidence.
- `fleetone.repair.update.log` — immutable RO workflow/update evidence.

## Final predecessor extensions

- `fleet.vehicle` — Repair/Open Repair counts, navigation and Create RO.
- `fleetone.pm.repair.code` — Repair Jobs count + tire-procedure context; no duplicate master.
- `fleetone.vehicle.pm.schedule` — reverse Repair navigation.
- `fleetone.vehicle.tickler` — reverse Repair navigation.
- `fleetone.tickler.repair.package.wizard` — create RO(s) from selected Ticklers.
- `fleetone.vendor` — Repair navigation/history integration.
- `fleetone.part` — Repair usage navigation.
- `res.company` / `res.config.settings` — only Repair-specific Stock consumption destination;
  Base retains default RO note/mode/location and Inventory retains default Part source.
- `fleetone.tracker.unit` — exact original bridge.

## Final transient models

- `fleetone.repair.close.wizard`.
- `fleetone.repair.reopen.wizard`.
- `fleetone.repair.due.pm.wizard`.
- `fleetone.repair.due.tickler.wizard`.

## Explicit ownership decisions

Repair Code=REUSE PM authority; Assembly/Component=REUSE Component Category; Cost Code=REUSE
Base; mechanic=REUSE Driver; Vendor=REUSE Vendor; Part/quantity=REUSE Inventory + Odoo Stock;
Meter=CALL Meter owner service; PM=CALL PM owner APIs; Tickler=CALL Tickler owner APIs.
Workshop #23, Maintenance History #24 and Recall #25 are DEFER_WITH_CONTRACT. Tutorial public
routes/templates are REJECT_WITH_REASON because they add no Repair business capability and
would enlarge attack/UI surface.


