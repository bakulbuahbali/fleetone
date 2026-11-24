


# FleetOne Fuel — Full Structural Inventory

## Original active baseline

The supplied original `fleetone_fuel` directory contains 14 files total. Two basenames begin with digit `0` (`00__manifest__.py`, `models/00__init__.py`) and are excluded by the user's backup rule. The remaining **12 active files** contain an unfinished Odoo scaffold and a detailed `docs/folder_file_structure.md`; there is no active production Fuel ORM domain to preserve verbatim.

## Final persistent models owned by #15

1. `fleetone.fuel.type`
2. `fleetone.fuel.tank`
3. `fleetone.fuel.pump`
4. `fleetone.fuel.ticket`
5. `fleetone.fuel.tank.receipt`
6. `fleetone.fuel.import.batch`
7. `fleetone.fuel.import.line`
8. `fleetone.fuel.recovery.run`

## Transient models

1. `fleetone.fuel.post.wizard`
2. `fleetone.fuel.recalculate.wizard`
3. `fleetone.fuel.import.pump.wizard`
4. `fleetone.fuel.update.tank.wizard`
5. `fleetone.fuel.recover.wizard`
6. `fleetone.fuel.void.wizard`

## Extensions

- `fleet.vehicle`
- `stock.picking`
- `stock.move`
- `fleetone.inventory.transaction`
- `fleetone.document.type`
- `fleetone.document`
- `mail.activity`
- `res.company`
- `res.config.settings`

Machine-derived final counts are written into `docs/SOURCE_STATIC_VALIDATION.txt` by `scripts/validate_manifest.py`.
