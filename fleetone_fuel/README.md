


# FleetOne Fuel Management

`fleetone_fuel` is FleetOne addon **#15** for Odoo 19 Community. It owns conventional fuel/BBM operations that were intentionally left to this named owner by `fleetone_fluid`: Fuel Type policy, Fuel Tank, Fuel Pump, Fuel Ticket, Fuel Pump Interface import, MPG/GPH-style efficiency, anomaly validation, Update Tank weighted-average cost, posted history and recovery.

## Core architecture

- Canonical Unit remains Odoo `fleet.vehicle` extended by FleetOne.
- Canonical physical stock remains Odoo Stock (`stock.quant`, `stock.move`, `stock.picking`).
- `fleetone.inventory.master` is the FleetOne Part/location policy and average-cost snapshot owner.
- `fleetone.inventory.transaction` is immutable FleetOne stock-business evidence; Fuel appends `transaction_type='fuel'` through its protected owner API.
- `fleetone_meter` remains authoritative for Unit meters and readings; Fuel submits evidence through `create_reading_from_source(..., source='fuel')`.
- `fleetone_documents` remains the digital evidence owner.
- Non-fuel oil/coolant/hydraulic tickets remain owned by `fleetone_fluid` (#14).

## Workflows

Fuel Ticket: `Draft → Validated → [Waiting Stock] → Posted`, with controlled `Void / Reverse` and `Cancelled` paths. Tagged tickets can be batch-posted. Posted tickets are historical evidence rather than freely editable rows.

Update Tank creates a real Odoo incoming stock receipt and updates FleetOne Inventory weighted-average cost after the picking is Done. Tank on-hand is computed from Odoo Stock; there is no parallel authoritative quantity engine.

Fuel Pump Interface accepts a UTF-8 CSV and creates **Draft** Fuel Tickets only. Normal validation/posting remains mandatory. External transport/provider integration is reserved for `fleetone_integration` (#38).

## Pump CSV contract

Required headers:

`external_reference,transaction_datetime,pump_code,unit_id,quantity,meter_reading,unit_cost`

## Runtime boundary

This package is delivered as source/static validated. Windows Odoo install/upgrade and tagged Odoo tests are separate runtime gates and must not be inferred from source validation.
