
# FleetOne Vendor — Full Structural Inventory

## Baseline and corrected counts

| Evidence | Original active | Corrected source |
|---|---:|---:|
| Active/candidate files | 45 | 60 |
| Model identities | 12 | 14 |
| Declared fields | 242 | 271 |
| Declared methods | 100 | 146 |
| XML IDs | 96 | 110 |
| ACL IDs | 9 | 37 |

Original baseline excludes every basename starting with character `0`.  `docs/original_active_inventory.json` is the machine-readable preservation contract.

## Corrected model inventory

| Model | Fields | Methods | Decision |
|---|---:|---:|---|
| `fleetone.integration.mixin` | 9 | 16 | KEEP_AND_HARDEN |
| `fleetone.vendor` | 54 | 34 | KEEP_AND_HARDEN |
| `fleetone.vendor.contract` | 38 | 15 | KEEP_AND_HARDEN |
| `fleetone.vendor.contract.line` | 11 | 2 | KEEP_AND_HARDEN |
| `fleetone.vendor.history` | 22 | 14 | KEEP_AND_HARDEN |
| `fleetone.vendor.lookup.result` | 9 | 1 | ADD_FOR_FLEETWISE_ZIP_LOCATOR |
| `fleetone.vendor.lookup.wizard` | 8 | 4 | ADD_FOR_FLEETWISE_ZIP_LOCATOR |
| `fleetone.vendor.price.level` | 19 | 15 | KEEP_AND_HARDEN |
| `fleetone.vendor.rating` | 5 | 1 | KEEP_AND_HARDEN |
| `fleetone.vendor.service.rating` | 32 | 17 | KEEP_AND_HARDEN |
| `fleetone.vendor.service.rating.line` | 7 | 1 | KEEP_AND_HARDEN |
| `fleetone.vendor.tax.code` | 11 | 6 | KEEP_AND_HARDEN |
| `fleetone.vendor.terms` | 19 | 12 | KEEP_AND_HARDEN |
| `fleetone.vendor.zip.coverage` | 27 | 7 | KEEP_AND_HARDEN |

## Source corrections that affect structure

- The original source declared `fleetone.vendor.zip.coverage` twice in separate Python files.   The corrected source has one full owner model plus a compatibility extension; all original ZIP fields and methods remain.
- `fleetone.integration.mixin` remains an original model contract and is now actually inherited by `fleetone.vendor`.
- Two transient ZIP-locator models were added: `fleetone.vendor.lookup.wizard` and `fleetone.vendor.lookup.result`.
- No original model, field, method, XML ID, or ACL ID is missing from the corrected source.

## Constraint migration

All six original legacy SQL-constraint blocks were migrated to Odoo 19 `models.Constraint`: Vendor code/partner uniqueness, Price Level code uniqueness, Terms code uniqueness, Vendor Tax code uniqueness, Service Rating reference uniqueness, and ZIP priority/radius checks.

## Preservation result

`ORIGINAL_ACTIVE_FEATURE_LOSS: NONE` at source/static level. Runtime behavior must still be proven on Windows Odoo.

