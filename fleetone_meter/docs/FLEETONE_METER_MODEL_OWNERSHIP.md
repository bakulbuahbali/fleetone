# FleetOne Meter — Model Ownership

## Canonical ownership

`fleet.vehicle` remains the sole persistent Unit Master. `fleetone_meter` owns Unit meter devices, Unit meter readings, replacement continuity/evidence, and meter validation rules.

| Contract | Named owner | Meter relationship |
|---|---|---|
| Unit identity / Unit lifecycle | `fleetone_vehicle` over `fleet.vehicle` | Meter references Unit; never duplicates Unit identity |
| Meter Master | `fleetone_meter` | **Owner** |
| Meter Reading | `fleetone_meter` | **Owner** |
| Meter replacement/cutover | `fleetone_meter` | **Owner** |
| Meter validation rules | `fleetone_meter` | **Owner** |
| Native Odoo odometer record | Odoo `fleet` | Meter creates traceable synchronized evidence; native model remains Odoo-owned |
| Tracker location/history | `fleetone_tracker` | Meter validates/consumes meter snapshots without stealing Tracker history |
| Documents/attachments | `fleetone_documents` | Meter links evidence through document extension |
| Component usage counters | `fleetone_component` | Not merged into Unit Meter engine |
| Inventory | `fleetone_inventory` (#13) | Downstream consumer only |
| Fluid | `fleetone_fluid` (#14) | Downstream reading source contract only |
| Fuel | `fleetone_fuel` (#15) | Downstream reading source contract only |
| PM schedules | `fleetone_pm` (#20) | Downstream consumer; replacement records carry-forward intent only |
| Repair / Trip / Reporting / Alerts / Integration / AI | respective later addons | Downstream consumers, no reverse dependency |

## Dependency direction

Addon #12 may depend on standard Odoo and completed FleetOne #1-#11 only. It must not import, reference XML IDs from, or declare dependencies on #13-#40. Future addons may depend on Meter and call public Meter services.

## No-loss rule

A model being moved from an earlier temporary owner to `fleetone_meter` is not permission to rename/delete its persistent identity. Historical names handed off by Vehicle are deliberately restored here to protect database and cross-addon compatibility.

