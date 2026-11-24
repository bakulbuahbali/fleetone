# FleetOne Fluid — Model Ownership

## Owned here

| Contract | Owner | Decision |
|---|---|---|
| Non-fuel Fluid Type | `fleetone_fluid` | `fleetone.fluid.type` canonical owner |
| Fluid Ticket lifecycle | `fleetone_fluid` | `fleetone.fluid.ticket` canonical owner |
| Posted Fluid Ticket history | `fleetone_fluid` | same canonical ticket row in Posted state; no duplicate posted table |
| Recover Fluid Ticket audit evidence | `fleetone_fluid` | `fleetone.fluid.recovery.run` immutable evidence |
| Tagged/Post Tagged workflow | `fleetone_fluid` | controlled wizard + ticket actions |

## Predecessor authorities reused

| Contract | Authority | Fluid relationship |
|---|---|---|
| Unit | `fleetone_vehicle` / `fleet.vehicle` | Many2one only; no second Unit master |
| Component | `fleetone_component` | optional installed serviced component |
| Meter | `fleetone_meter` | calls `create_reading_from_source(... source='fluid')` |
| Physical stock | Odoo Stock | outgoing issue and physical reversal |
| FleetOne inventory profile/history | `fleetone_inventory` | controlled Inventory Master snapshot + immutable ledger append |
| Documents | `fleetone_documents` | typed Fluid Ticket target/scope extension |
| Cost Code | `fleetone_base`/`fleetone_cost` | reuses `fleetone.cost.code`; no cost-code duplicate |

## Later named owners intentionally not stolen

| Original Fluid scaffold intent | Named owner | Disposition |
|---|---|---|
| Tank Code / tank balances | `fleetone_fuel` #15 | MOVE_TO_NAMED_OWNER |
| Pump Code | `fleetone_fuel` #15 | MOVE_TO_NAMED_OWNER |
| Fuel Pump Interface/import | `fleetone_fuel` #15 | MOVE_TO_NAMED_OWNER |
| Update Tank weighted average fuel purchase | `fleetone_fuel` #15 + Inventory authority | MOVE_TO_NAMED_OWNER |
| MPG/GPH/tank-capacity fuel anomaly model | `fleetone_fuel` #15 | MOVE_TO_NAMED_OWNER |
| Contract master | `fleetone_contract` #32 | MOVE_TO_NAMED_OWNER |
| PM/maintenance execution | `fleetone_pm` #20 / `fleetone_repair` #22 | DEFER_WITH_CONTRACT |
| External pump/API integration | `fleetone_fuel` #15 / `fleetone_integration` #38 | DEFER_WITH_CONTRACT |

This split is deliberate because the published FleetOne order defines #14 as fluid consumption and #15 as BBM/tank/pump/MPG-GPH.


