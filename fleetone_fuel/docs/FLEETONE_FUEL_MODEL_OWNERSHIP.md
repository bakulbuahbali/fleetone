


# FleetOne Fuel — Model Ownership

## Owned here

| Contract | Canonical owner/model |
|---|---|
| Fuel Type policy | `fleetone_fuel` / `fleetone.fuel.type` |
| Tank Code / tank policy | `fleetone_fuel` / `fleetone.fuel.tank` |
| Pump Code | `fleetone_fuel` / `fleetone.fuel.pump` |
| Fuel Ticket + Posted history | `fleetone_fuel` / `fleetone.fuel.ticket` |
| Update Tank receipt/WAC evidence | `fleetone_fuel` / `fleetone.fuel.tank.receipt` |
| Pump Interface import evidence | `fleetone_fuel` / `fleetone.fuel.import.batch`, `fleetone.fuel.import.line` |
| Recover Fuel Tickets evidence | `fleetone_fuel` / `fleetone.fuel.recovery.run` |

## Reused predecessor authorities

| Contract | Authority | Fuel usage |
|---|---|---|
| Unit identity | `fleetone_vehicle` / `fleet.vehicle` | Many2one only; no second Unit master |
| Fuel vendor profile | `fleetone_vendor` + partner fuel role | Vendor relation and qualification |
| Cost Code | `fleetone_base` / `fleetone_cost` | Cost classification only; no accounting engine |
| Meter | `fleetone_meter` | `create_reading_from_source(... source='fuel')` |
| Physical stock | Odoo Stock | Tank on-hand and receipt/issue/reversal |
| Inventory policy/WAC | `fleetone_inventory` | Inventory Master protected services |
| Inventory ledger | `fleetone_inventory` | immutable `transaction_type='fuel'` evidence |
| Digital evidence | `fleetone_documents` | typed Fuel Ticket scope/link |
| Non-fuel fluid | `fleetone_fluid` | remains separate and unchanged |

## Later named owners not stolen

| Intent | Named owner | Decision |
|---|---|---|
| Auto-PO / Purchase workflow | `fleetone_purchase` #18 | DEFER_WITH_CONTRACT |
| Fuel anomaly notification engine | `fleetone_alerts` #35 | DEFER_WITH_CONTRACT; Fuel exposes searchable anomaly evidence |
| Cross-domain enterprise reports | `fleetone_reporting` #36 | DEFER_WITH_CONTRACT; local Fuel pivot/graph/QWeb retained |
| External pump/API provider transport | `fleetone_integration` #38 | DEFER_WITH_CONTRACT; local file import retained |
| Driver/field mobile API | `fleetone_mobile` #39 | DEFER_WITH_CONTRACT |
