
# FleetOne Supplies — Odoo 19 Community

`fleetone_supplies` is addon #17 of standalone FleetOne. It implements FleetWise **Supplies Inventory Transaction** as a controlled non-Repair-Order issue of inventory Parts to an active FleetOne Employee / Driver, with an optional Unit / Vehicle reference for operational context.

## FleetWise business flow

FleetWise defines three business steps: select the inventory location and employee, select the Parts/quantities, then post the Supply Transaction to update inventory. FleetOne adapts this to **Draft → Ready → Waiting for Odoo Stock → Posted**, with Cancel/Reset available only before completed physical stock evidence exists.

Posted documents are immutable except the predecessor-approved internal note field. Corrections are made through a new controlled transaction rather than rewriting stock or historical evidence.

## Canonical authorities

- Odoo `stock.picking` / `stock.move` / `stock.quant` remain the physical stock authority.
- `fleetone_inventory` owns Part profiles, source Inventory Master, operational location average cost and immutable `fleetone.inventory.transaction` evidence.
- `fleetone_driver` owns the canonical FleetOne Employee / Driver recipient.
- `fleet.vehicle` remains the sole Unit master; no `fleetone.vehicle.master` is created.
- `fleetone_base` owns Department and core FleetOne master contracts.
- `fleetone_cost` supplies Cost Tags used for operational analytics.

Supplies never writes `stock.quant` directly. It creates a controlled Odoo Stock issue from a FleetOne-enabled internal location to an Inventory/Loss consumption location and then appends immutable Inventory evidence with `transaction_type="supplies"`.

## Cost semantics

A Supplies issue consumes stock at the captured FleetWise source location average unit cost. The issue reduces quantity/value but does not recalculate that location's average unit cost. This is operational FleetOne evidence; Odoo's own accounting/valuation remains authoritative for financial stock valuation.

## Direct integration dependencies

The addon explicitly declares the predecessor contracts it consumes: `fleetone_base`, `fleetone_vehicle`, `fleetone_component`, `fleetone_inventory`, `fleetone_driver` and `fleetone_cost`, in addition to required Odoo modules.

`fleetone_transfer` #16 may be installed as the immediately preceding addon, but Supplies does not call Transfer-owned APIs and therefore does not add an artificial direct dependency. Both operations share Inventory/Odoo Stock authorities.

## Enterprise workflow and UI

The primary Supplies Issue includes a real statusbar and workflow actions for **Check Availability**, **Mark Ready**, **Post Supplies Issue**, **Sync Stock Result**, **Cancel** and **Reset to Draft**. Smart buttons navigate to Odoo Stock Issue, immutable Inventory Transactions, Source Inventory, recipient and Unit. Posted documents provide **Create Similar Issue** and **Print Issue Note** body actions.

Part lines expose live On Hand/Available values, Cost/Analytic Tags and row actions to open Part, Source Inventory and Odoo Stock Move. Header browsing includes List/Search/Kanban/Form; line analysis includes List/Search/Pivot/Graph. Driver, Part and Unit masters receive read-only Supplies history smart buttons. A QWeb Supplies Issue Note provides printable handover evidence.

## Security

`fleetone_supplies` owns dedicated **Supplies Viewer / User / Auditor / Manager** roles. They deliberately imply the matching Inventory roles rather than granting every Inventory User Supplies issue authority. ACLs, company rules, workflow methods and module-private capability tokens are the actual authorization boundary; button visibility is not security.

## Source preservation

Every original basename beginning with digit `0` is excluded as backup. The original active scaffold contains no executable Supplies ORM engine, but its manifest and design document define the intended business capabilities. Those meaningful contracts are implemented here; the old ACL XML ID is preserved on the real header model; commented public tutorial routes/templates are rejected with documented reason.

## Validation status

Deterministic source/static validation is **PASS**. The package has **not** been executed on the user's Windows Odoo database by ChatGPT. Fresh install, upgrade, tagged tests, stock workflow, report rendering and security acceptance remain a separate runtime gate.

