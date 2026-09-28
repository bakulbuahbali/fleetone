# FleetOne License Type — Addon #9 Handoff Matrix

## Why the handoff is required

Old `fleetone_license` (#9) owns a rich `fleetone.license.type` master, while `fleetone_license_cert` (#8) already needs License Type for Driver License. Depending on #9 from #8 would reverse the published dependency order. Defining two type masters would create synchronization and migration debt.

Decision: **MOVE_TO_NAMED_OWNER / EARLY CANONICAL OWNER = `fleetone_license_cert` #8**.

## Preserved addon #9 contract

| Contract | Active #9 count | #8 result |
|---|---:|---|
| License Type fields | 38 | ALL PRESERVED |
| License Type methods | 24 | ALL PRESERVED |
| `models.Constraint` declarations | 5 | ALL PRESERVED |
| Identity `fleetone.license.type` | 1 | SAME IDENTITY |

Addon #8 additionally supplies compatibility aliases needed by its active Driver License source: `default_reminder_days`, `requires_expiry`, `mandatory`, `country_id`, `notes`, and Driver-specific counters/actions.

## Future addon #9 rules

When `fleetone_license` is rebuilt:

1. it must depend on `fleetone_license_cert`;
2. it must **not redefine** `fleetone.license.type` as a second master;
3. Unit/Vehicle License and Permit engines may extend/use the existing type master;
4. its old `fleetone.employee.license` is an overlapping employee-license engine and must be reconciled to the canonical Driver/Employee evidence owned by #8 rather than run in parallel;
5. its Unit License model remains #9-owned;
6. any migration from old `fleetone.employee.license` must preserve data before the duplicate engine is retired.

## Static evidence

`scripts/license_type_handoff_from_addon_9.json` is generated from the active old addon #9 source and is checked by the final source validator.

