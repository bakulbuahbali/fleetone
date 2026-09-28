# FleetOne Inventory — Downstream Contract Matrix

| Later owner | Stable Inventory contract | Rule |
|---|---|---|
| #14 `fleetone_fluid` | may consume Part/location and append owner-linked inventory evidence; fuel/fluid stock bridge setting exists | No Inventory reverse dependency |
| #15 `fleetone_fuel` | same neutral stock/location foundation | No duplicate tank/fuel engine here |
| #16 `fleetone_transfer` | owns inventory transfer execution; may use Part, Inventory Master, Stock and transaction ledger owner API | Transfer is not implemented in #13 |
| #17 `fleetone_supplies` | owns employee/non-repair issue; may append `supplies` transaction evidence | Employee issue not implemented here |
| #18 `fleetone_purchase` | owns PO, PO receipt and automated PO generation; consumes Low Stock/suggested order + supplier policy | Quick Receive remains separate one-step receipt |
| #19 `fleetone_tire` | may use standard stock + FleetOne location/bin foundation for tire-specific inventory | No tire engine here |
| #20 `fleetone_pm` | may read parts/reorder context only | No PM ownership here |
| #22 `fleetone_repair` | owns Repair Order part consumption and `repair` inventory evidence | No Repair dependency here |
| #30/#31 Tool Inventory/Tool | may reuse stock/location patterns where semantically valid | Do not force generic Part ownership onto serialized tool engine |
| #35 Alerts | may inspect low-stock status | Current cron only creates idempotent low-stock activities |
| #36 Reporting | reads immutable transactions and inventory master snapshots | No report owner reverse dependency |
| #38 Integration | may submit stock operations through named owner APIs | Direct immutable-ledger RPC write remains forbidden |
| #40 AI Predictive | may consume historical inventory facts | History remains immutable |

