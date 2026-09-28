
# FleetOne Transfer — Full Structural Inventory

## Original active baseline (basenames not starting with 0)

14 active files were present: README, package init/manifest, controller stubs, demo stub, folder structure document, model init/tutorial stub, two active Tracker bridge files, one unsafe ACL row, and two commented view/template scaffolds. Two backup files were excluded by rule: `00__manifest__.py` and `models/00__init__.py`.

## Corrected persistent models / extensions

- `fleetone.inventory.transfer` — business header/workflow over `fleetone.inventory.document.mixin`.
- `fleetone.inventory.transfer.line` — Part/quantity and source/destination posting evidence.
- `stock.picking` — protected `fleetone_inventory_transfer_id` trace link + smart navigation.
- `stock.move` — protected `fleetone_inventory_transfer_line_id` trace link.
- `fleetone.tracker.history` — preserved transfer bridge fields/methods.
- `fleetone.tracker.unit` — preserved `_prepare_transfer_bridge_payload`.

## Data / security / UI

- company record rules for header and line;
- Viewer/User/Auditor/Manager ACL matrix reusing FleetOne Inventory roles;
- Transfer sequence;
- explicit Odoo 19 List/Search/Form views;
- workflow action buttons and statusbar;
- four transfer smart/navigation buttons plus Odoo Picking back-link;
- embedded One2many row action buttons;
- Transfer Evidence QWeb PDF action/template;
- post-install core/security/UI tests;
- deterministic source validator and enterprise evidence docs.

