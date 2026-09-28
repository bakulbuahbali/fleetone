# FleetOne License & Certification — Full Structural Inventory

## Inventory boundary

- Project: FleetOne standalone
- Addon: `fleetone_license_cert` (#8)
- Target: Odoo 19 Community
- Authoritative implementation baseline: active source from the supplied full FleetOne export
- Backup exclusion: every file whose basename begins with digit `0`
- Functional blueprint: FleetWise Documentation Version 6, Employee License / Certification
- Predecessor contract: finished `fleetone_driver` (#7)
- Runtime boundary: this inventory is source/static evidence only

## Original active addon

The original active `fleetone_license_cert` source contains **21 active files** after excluding digit-prefixed backups. Its executable model contract contains **9 model identities/extensions**.

| Original identity | Active fields | Active methods | Constraint declarations | Decision |
|---|---:|---:|---:|---|
| `fleetone.certification.type` | 25 | 10 | 1 | KEEP_AND_HARDEN |
| `fleetone.driver.certification` | 31 | 24 | 1 | KEEP_AND_HARDEN |
| `fleetone.driver.license` | 27 | 20 | 1 | KEEP_AND_HARDEN |
| `fleet.vehicle` licensing extension | 18 | 10 | 0 | MOVE_TO_NAMED_OWNER → #9 |
| `hr.employee` extension | 19 | 12 | 0 | KEEP_AND_HARDEN |
| `fleetone.license.cert.mixin` | 26 | 25 | 0 | KEEP_AND_HARDEN |
| `fleetone.permit` | 31 | 20 | 1 | MOVE_TO_NAMED_OWNER → #9 |
| `res.partner` extension | 16 | 15 | 0 | KEEP_AND_HARDEN |
| `fleetone.vehicle.license` | 26 | 19 | 1 | MOVE_TO_NAMED_OWNER → #9 |

The original active ACL file contains the compatibility ID `access_fleetone_license_cert_fleetone_license_cert`. It is retained in the corrected package but safely repointed to the real Driver License model instead of the deleted scaffold model.

## Predecessor Driver handoff reconciled in addon #8

Finished addon #7 explicitly handed the following identities/contracts to addon #8:

| Handoff identity | Contract fields | Contract methods | Final ownership |
|---|---:|---:|---|
| `fleetone.driver.license` | 17 | 6 | Reconciled into canonical Driver License |
| `fleetone.driver.medical` | 17 | 5 | Reclaimed and implemented here |
| `fleetone.driver.training` | 17 | 14 | Reclaimed and implemented here |

No handoff identity is implemented as a second parallel Driver master.

## Early reconciliation of addon #9 License Type

The active source of later addon #9 defines `fleetone.license.type`, but addon #8 needs that shared master now. To avoid a reverse dependency and a future duplicate master, the **complete active addon #9 License Type contract is reclaimed early** into addon #8:

- 38 original addon #9 License Type fields preserved;
- 24 original addon #9 License Type methods preserved;
- 5 original addon #9 Odoo 19 `models.Constraint` declarations preserved;
- addon #8 compatibility aliases added for its active Driver License source;
- Unit-specific counts/actions are dynamic forward hooks only and do not load a Unit License engine.

Exact handoff evidence: `scripts/license_type_handoff_from_addon_9.json`.

## Corrected package structure

The final source contains **13 unique model/extension identities** represented by focused model/wizard files:

1. `fleetone.license.cert.access.mixin`
2. `fleetone.license.cert.mixin`
3. `fleetone.license.type`
4. `fleetone.certification.type`
5. `fleetone.driver.license`
6. `fleetone.driver.certification`
7. `fleetone.driver.medical`
8. `fleetone.driver.training`
9. `fleetone.driver` extension
10. `hr.employee` extension
11. `res.partner` extension
12. `res.config.settings` extension
13. `fleetone.license.cert.renewal.wizard`

Current final source declarations before packaging:

- model/extension class declarations: **17**
- declared fields across those class declarations: **270**
- declared methods across those class declarations: **239**
- Odoo 19 `models.Constraint` declarations: **8**
- legacy `_sql_constraints`: **0**
- loaded XML IDs: **64**
- ACL rows: **18**
- prepared Odoo test methods: **38**

## Executable ownership exclusions

The corrected addon intentionally does **not** declare these later-owner engines:

- `fleetone.vehicle.license`
- `fleetone.permit`
- vehicle licensing fields/engine on `fleet.vehicle`
- `fleetone.employee.license` from the old addon #9 source as a competing employee-license engine
- `fleetone.driver.time`
- Documents engine models

They are not silently discarded. Their ownership/migration contracts are documented in the Master Model Registry and Downstream Contract Matrix.

## Packaging exclusions

The final production package must contain no:

- basename beginning with digit `0`;
- `.ssh` source-repair scripts;
- `__pycache__` directories;
- `.pyc` / `.pyo` bytecode;
- runtime logs/evidence claiming execution that did not occur;
- Core247 dependency;
- later FleetOne hard dependency.

## Preservation result

`ORIGINAL_ACTIVE_FEATURE_LOSS: NONE` means every active business contract is either implemented/hardened in addon #8 or explicitly transferred to a named published owner. It does not mean the later owner or Windows runtime has already passed acceptance.

