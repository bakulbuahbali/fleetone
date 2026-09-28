# FleetOne Tracker — Model Ownership

## Owned by addon #11

- `fleetone.tracker.unit`
- `fleetone.tracker.location`
- `fleetone.tracker.rate`
- `fleetone.tracker.history`
- `fleetone.vehicle.tracker.device`
- `fleetone.vehicle.tracker.assignment`
- `fleetone.vehicle.tracker.history`
- `fleetone.transfer.unit.wizard`
- Tracker-specific extension fields/methods on `fleet.vehicle`, `res.company`, and `res.config.settings`.

## Canonical identities reused

- Unit/vehicle identity remains standard `fleet.vehicle`.
- Partner/customer/vendor contact identity remains `res.partner`; no duplicate partner master is created.
- Currency remains `res.currency` through company currency.

## Explicitly not owned here

- authoritative meter readings/history — `fleetone_meter` #12;
- formal transfer transaction engine — `fleetone_transfer` #16;
- assignment dispatch/history — `fleetone_assignment` #26;
- Tool Inventory — `fleetone_tool_inventory` #30;
- Tool Kit/Tool operational engine — `fleetone_tool` #31;
- contract revenue/invoicing — `fleetone_contract` #32 and later accounting owners;
- reporting/dashboard/mobile/AI — their named later addons.

