
# FleetOne Transfer Architecture

`fleetone_transfer` is a business-document owner layered on Odoo Stock and FleetOne Inventory.

The header inherits the established Inventory document workflow instead of duplicating state/security primitives. Lines reference `fleetone.part`. Posting creates one Odoo internal Picking with one Stock Move per Part. After Odoo marks the moves Done, FleetOne reads actual physical quantities, preserves the source location average cost, calculates the receiving location's weighted average cost through Inventory's protected owner service, and appends immutable `fleetone.inventory.transaction` evidence.

This design deliberately avoids a parallel quantity table and avoids direct `stock.quant` mutation. It also avoids conflating the Inventory transfer with `fleetone_tracker`'s Unit Transfer workflow.

