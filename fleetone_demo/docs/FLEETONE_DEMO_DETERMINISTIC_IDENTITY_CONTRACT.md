

# FleetOne Demo — Deterministic Quick Identity Contract (v27)

## Purpose

Quick Demo must be repeatable for the same Dataset profile/reference date/seed without depending on the mutable position of production business sequences. Production sequences remain owned by their functional addons. Demo neither creates, resets, rewinds, synchronizes nor advances those counters for semantic identity.

## Exact contract

| E4 bucket | Owner model | Identity field | Exact Quick value(s) | Production fallback made explicit |
|---|---|---|---|---|
| Fuel | `fleetone.fuel.ticket` | `name` | `NLD-Q-FUEL-01`, `NLD-Q-FUEL-02` | model sequence/default path bypassed by explicit name |
| Fluid | `fleetone.fluid.ticket` | `name` | `NLD-Q-FLUID-01` | model sequence/default path bypassed by explicit name |
| Transfer | `fleetone.inventory.transfer` | `name` | `NLD-Q-TRF-01` | inherited `fleetone.inventory.document.mixin` hook `_inventory_sequence_code = fleetone.inventory.transfer` |
| Supplies | `fleetone.supplies.tx` | `name` | `NLD-Q-SUP-01` | inherited `fleetone.inventory.document.mixin` hook `_inventory_sequence_code = fleetone.supplies.tx` |
| Purchase Order | `purchase.order` | `name` | `NLD-Q-RFQ-01` | Odoo Purchase order name-sequence fallback bypassed by explicit name |
| Tire | `fleetone.tire` | `tire_id` | `NLDQTIRE000001` … `NLDQTIRE000004` | FleetOne tire code sequence bypassed |
| Tickler | `fleetone.vehicle.tickler` | `code` | `NLD-Q-TICK-01` | owner code sequence/default bypassed |
| Tool Inventory | `fleetone.tool.inventory` | `code` | `NLD-Q-TOOL-01`, `NLD-Q-TOOL-02` | owner code sequence/default bypassed |
| Tool Assignment | `fleetone.tool.assignment` | `name` | `NLD-Q-TA-01` | owner name sequence/default bypassed |
| Assignment | `fleetone.assignment` | `name` | `NLD-Q-ASG-01` | owner name sequence/default bypassed |
| Trip | `fleetone.trip` | `name` | `NLD-Q-TRIP-01` | owner name sequence/default bypassed |

**Coverage: 11 sequence-sensitive buckets / 16 direct records.**

## Fail-closed gates

1. Source Compatibility requires the local `fleetone.demo.deterministic.identity` service.
2. The service verifies all 11 owner identity fields exist.
3. Transfer and Supplies must expose the exact inherited `_inventory_sequence_code` hooks from the current source contract.
4. E4 still validates all 15 prerequisite buckets for model/field/user/security semantics.
5. Immediately before any owner `create()`, E4 delegates to the deterministic identity service and requires exact value/cardinality equality.
6. `False`, `None`, blank, `New`, and `/` are forbidden sequence markers.
7. Quick ownership/reset semantics remain 55 active slots = 48 `created_owned` + 7 `side_effect_owned`, with 19 reference-only bindings.

## Runtime truth

This is source/static contract closure. Odoo 19 runtime acceptance for v27 remains **NOT_RUN** until the user's target instance executes Source Compatibility → Generate Quick → Validate Quick → Reset Preview → Reset Quick → Rebuild Quick.


