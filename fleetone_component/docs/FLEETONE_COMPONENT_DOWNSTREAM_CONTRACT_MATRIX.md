# FleetOne Component — Downstream Contract Matrix

The current 40-addon source export contains no active later-addon executable dependency on Component model names yet. The corrected Vehicle addon does, however, explicitly transfer two legacy Unit Component contracts to this addon.

| Consumer / future owner | Stable Component contract | Direction |
|---|---|---|
| `fleetone_vehicle` | `fleet.vehicle` component smart integration; ownership handoff for `fleetone.vehicle.component.type` and `fleetone.vehicle.component` | Vehicle → Component handoff already honored |
| `fleetone_meter` | May consume component-specific snapshots/readings but owns vehicle meter replacement/history | later → Component only |
| `fleetone_pm` | May consume template component service policy and Registry usage; owns Unit PM schedule/due engine | later → Component only |
| `fleetone_repair` / `fleetone_workshop` | May consume Registry, Component Code, current warranty status, events/cost snapshots | later → Component only |
| `fleetone_inventory` / `fleetone_transfer` / `fleetone_purchase` | May bridge serialized component identity to stock/purchase flows | later → Component only |
| `fleetone_recall` | May create recall-linked component events through a later bridge | later → Component only |
| reporting/dashboard/integration/AI | Registry/event/warranty/usage models are stable analytics inputs | later → Component only |

`fleetone_component` has no manifest dependency, Python import, XML reference, or executable model choice pointing to a later FleetOne addon.




