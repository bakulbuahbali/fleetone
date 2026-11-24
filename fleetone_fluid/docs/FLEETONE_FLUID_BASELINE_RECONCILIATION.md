# FleetOne Fluid — Baseline Reconciliation

## Active-source rule

The supplied `fleetone_fluid` tree contains **14 files**. Exactly two basenames begin with digit `0` (`00__manifest__.py` and `models/00__init__.py`) and are user-designated backup/history. They are excluded. The authoritative active baseline therefore contains **12 files**.

The active implementation is mostly generated Odoo scaffold: the active manifest loads commented views/templates/demo, `models/models.py` contains no executable canonical Fluid model, controllers are commented, and the single ACL points to a nonexistent scaffold model. No executable active ORM model identity and no active XML ID were found.

The active `docs/folder_file_structure.md`, however, explicitly documents the intended Fluid domain. That intent is reconciled feature-by-feature in the preservation matrix rather than discarded because the scaffold is incomplete.

## Dependency/ownership reconciliation

The same active README publishes #14 Fluid as "cairan (oli, coolant, hydraulic)" and #15 Fuel as "BBM, tank, pompa, MPG/GPH". Therefore historical Tank/Pump/Fuel Interface/MPG-GPH content is assigned to #15 rather than duplicated in #14.

Completed #12 Meter explicitly reserves `source='fluid'` and a public owner service for #14. Completed #13 Inventory remains physical-stock/profile/ledger authority. The corrected addon consumes those contracts instead of creating parallel engines.

## Result

- Original active business intent accounted for: YES.
- Original active executable model loss: NONE (baseline had none).
- Legacy ACL external ID: PRESERVED as safe compatibility alias.
- Digit-prefixed production artifacts: NONE.
- Later-addon hard dependency: NONE.
## Odoo 19 UoM adaptation

The active scaffold predated Odoo 19 UoM internals. The corrected Fluid Type compatibility check uses the Odoo 19 common-reference hierarchy (`_has_common_reference`) rather than the removed legacy `uom.uom.category_id` surface. Volume master data continues to use Odoo's canonical Litre UoM.



