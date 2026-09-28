# FleetOne Tracker — Full Structural Inventory

## Original active baseline

The latest supplied full FleetOne export contains **21 active `fleetone_tracker` files** after
excluding every basename beginning with digit `0`.

Active model identities found in that source:

| Model | Active fields | Active methods | Decision |
|---|---:|---:|---|
| `fleet.vehicle` extension | 14 | 36 | KEEP_AND_HARDEN |
| `fleetone.tracker.unit` | 30 | 26 | KEEP_AND_HARDEN, with Tool fields handed off |
| `fleetone.tracker.location` | 32 | 17 | KEEP_AND_HARDEN |
| `fleetone.tracker.rate` | 33 | 28 | KEEP_AND_HARDEN |
| `fleetone.tracker.history` | 53 | 39 | KEEP_AND_HARDEN |
| `hr.employee` Tool extension | 14 | 30 | MOVE_TO_NAMED_OWNER #30/#31 |
| `fleetone.tool.inventory` | 49 | 38 | MOVE_TO_NAMED_OWNER #30 |
| `fleetone.tool.kit` | 30 | 30 | MOVE_TO_NAMED_OWNER #31 |
| `fleetone.tool.kit.line` | 14 | 5 | MOVE_TO_NAMED_OWNER #31 |

The original `models/tool_assignment.py` is empty and contributes no executable model contract.
Commented scaffold controllers/demo/views/models are `REJECT_WITH_REASON: NONFUNCTIONAL_SCAFFOLD`.

## Reclaimed predecessor handoff

`fleetone_vehicle` explicitly assigned these identities to `fleetone_tracker`:

- `fleetone.vehicle.tracker.device` — 34 fields, 7 original methods, two legacy unique constraints;
- `fleetone.vehicle.tracker.assignment` — 13 fields, 5 original methods;
- `fleetone.vehicle.tracker.history` — 9 fields, 1 original method.

All fields are represented in the corrected owner. Device IMEI and serial uniqueness are now
Odoo 19 `models.Constraint` declarations.

## Final persistent Tracker-owned models

1. `fleetone.tracker.unit`
2. `fleetone.tracker.location`
3. `fleetone.tracker.rate`
4. `fleetone.tracker.history`
5. `fleetone.vehicle.tracker.device`
6. `fleetone.vehicle.tracker.assignment`
7. `fleetone.vehicle.tracker.history`

Also extended: `fleet.vehicle`, `res.company`, `res.config.settings`.
Transient workflow: `fleetone.transfer.unit.wizard`.

## Infrastructure inventory

- 5 Tracker role groups in one Odoo 19 privilege;
- allowed-company record rules on all seven persistent models;
- explicit ACL matrix;
- Tracker History sequence;
- 7 form/list/search view sets;
- Unit/Vehicle integration view;
- Tracker settings block;
- menus/actions;
- Transfer Unit wizard;
- post-init Tracker Master synchronization hook;
- 48 test methods;
- deterministic static validator and canonical Guardrail documentation.

