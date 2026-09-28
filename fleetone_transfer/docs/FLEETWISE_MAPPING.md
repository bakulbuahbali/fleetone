
# FleetWise Mapping — Transfer Inventory Transaction

FleetWise Documentation Version 6 pages 96–98 defines the transfer behavior implemented here.

| FleetWise behavior | FleetOne Odoo 19 implementation |
|---|---|
| Select location parts are taken from | `source_location_id`, restricted to enabled internal FleetOne Inventory stock locations |
| Select receiving location | `destination_location_id`, same company, enabled internal location, no parent/child overlap |
| Enter transaction date/time | inherited `transaction_date` |
| User name automatically captured | inherited `responsible_user_id` defaults to current user |
| Select Part | transfer One2many `part_id` over authoritative `fleetone.part` |
| Enter quantity transferred | positive `quantity`, duplicate Part blocked |
| Show source Part cost | live source `fleetone.inventory.master.average_cost`; frozen posting evidence on line |
| Receiving location cost uses weighted average | finalization calculates destination WAC from existing destination quantity/value + transferred quantity/value |
| Post Transfer updates inventory | controlled Odoo internal `stock.picking` / `stock.move` validation |
| Posted transfer cannot be changed / Closed | `state='posted'`; protected workflow + line immutability + immutable inventory ledger |

The source location's operational average cost is not reduced by moving quantity. The destination WAC is updated. Odoo stock valuation/accounting remains authoritative for financial valuation.

