# FleetOne License — Original Active Contract Inventory

## Boundary

- active original files after backup exclusion: **20**
- original model/extension identities: **8**
- original ACL compatibility ID: `access_fleetone_license_fleetone_license`
- legacy `_sql_constraints` declaration blocks: **1** (two checks in the abstract
  license mixin)

| Original identity | Fields | Methods | Constraint declarations | Decision |
|---|---:|---:|---:|---|
| `fleetone.license.mixin` | 18 | 24 | 1 | **KEEP_AND_HARDEN** |
| `fleetone.unit.license` | 31 | 35 | 3 | **KEEP_AND_HARDEN** |
| `fleetone.permit.type` | 48 | 23 | 6 | **KEEP_AND_HARDEN** |
| `fleetone.employee.license` | 38 | 32 | 3 | **MERGE_WITHOUT_LOSS** |
| `fleet.vehicle` | 16 | 9 | 0 | **KEEP_AND_HARDEN** |
| `hr.employee` | 16 | 8 | 0 | **KEEP_AND_HARDEN** |
| `res.config.settings` | 21 | 10 | 0 | **KEEP_AND_HARDEN** |
| `fleetone.license.type` | 38 | 24 | 5 | **MOVE_TO_NAMED_OWNER** |

## Backup and scaffold treatment

Files whose basename begins with digit `0` are backup/history and are not
packaged. The original active controllers and QWeb/views were commented
scaffolds, not operational business functions; they are replaced by real Odoo
19 backend views/actions and no public placeholder HTTP route is shipped.

## Constraint migration

The two legacy checks from the abstract mixin are enforced through Odoo 19
`models.Constraint` on the concrete Unit License table plus Python validation:

- non-empty License / Permit Number;
- non-empty Document Name.

