# FleetOne Base — Downstream Contract Matrix

This matrix is based on direct string/model/XML-ID references found in later **original active** FleetOne files (basename not starting `0`) plus the Base ownership contract. It records dependencies that Base must keep stable; it does not force Base to depend on later addons.

| Original downstream addon | Direct Base contracts observed | Base obligation |
|---|---|---|
| `fleetone_component` | `menu_fleetone_root` | Preserve names/API/XML IDs; no reverse dependency. |
| `fleetone_cost` | `fleetone.cost.code`, `menu_fleetone_root` | Preserve names/API/XML IDs; no reverse dependency. |
| `fleetone_pm` | `fleetone.pm.group` | Preserve names/API/XML IDs; no reverse dependency. |
| `fleetone_vehicle` | `fleetone.cost.code`, `fleetone.department`, `fleetone.location`, `menu_fleetone_root` | Preserve names/API/XML IDs; no reverse dependency. |
| `fleetone_vendor` | `fleetone.tax.code`, `menu_fleetone_root` | Preserve names/API/XML IDs; no reverse dependency. |

Additional Base contracts intentionally designed as extension hooks include `fleet.vehicle` FleetOne fields, company defaults, sequence/stage/audit/mail mixins, and FleetOne security role IDs. Later addons may extend these, but addon #1 remains standalone and cannot import later FleetOne models.
