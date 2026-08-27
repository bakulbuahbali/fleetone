# FleetOne Tool Inventory — Model Ownership

## Owned by addon #30
- `fleetone.tool.inventory`
- `fleetone.tool.category`
- `fleetone.tool.movement`
- `fleetone.tool.inspection`
- `fleetone.tool.inspection.item`
- `fleetone.tool.calibration`
- `fleetone.tool.physical.count`
- `fleetone.tool.physical.count.line`
- `fleetone.tool.event`
- three transient operator wizards.

## Extended owner-safely
- `hr.employee`
- `fleet.vehicle`
- `fleetone.tracker.unit`

## Reused canonical identities
- Unit: `fleet.vehicle`;
- employee: `hr.employee`;
- vendor: `fleetone.vendor`;
- cost classification: `fleetone.cost.code`;
- stock storage: `stock.location`;
- standard product/serial reference: `product.product` / `stock.lot`;
- operational location: `fleetone.location`.

## Explicitly not owned
- Tool Kit and Tool Assignment: addon #31 `fleetone_tool`;
- accounting/AP/asset depreciation posting: later/standard accounting owners;
- contract/compliance/alert/reporting/dashboard/integration/mobile/AI engines: their published later addons.
