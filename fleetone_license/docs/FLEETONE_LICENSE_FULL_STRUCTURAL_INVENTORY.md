# FleetOne License — Full Structural Inventory

## Original source

The supplied active addon contains **20** non-backup files and
**8** original model/extension identities. Detailed machine
evidence is in `scripts/original_active_contract.json`.

## Predecessor handoff

`fleetone_license_cert` #8 explicitly handed #9:

- `fleetone.vehicle.license` — 26-field / 19-method contract;
- `fleetone.permit` — 31-field / 20-method contract;
- `fleet.vehicle` licensing extension — 18-field / 10-method contract.

The complete old #9 `fleetone.license.type` contract (38 fields, 24 methods,
5 Odoo 19 constraints) is already canonical in #8 and is reused rather than
redefined.

## Corrected source topology

Persistent/abstract/transient identities exposed by the corrected package:

1. `fleetone.vehicle.license.access.mixin`
2. `fleetone.license.mixin`
3. `fleetone.license.type` extension
4. `fleetone.permit.type`
5. `fleetone.unit.license`
6. `fleetone.vehicle.license`
7. `fleetone.permit`
8. `fleetone.employee.license` read-only compatibility SQL view
9. `fleet.vehicle` extension
10. `hr.employee` extension
11. `res.partner` extension
12. `res.config.settings` extension
13. `fleetone.vehicle.document.renewal.wizard`

## Data/UI/security layers

- 3 sequences (Vehicle License, Permit, combined compatibility sequence).
- 2 Unit expiry/activity crons calling tested Python methods.
- 4-role security hierarchy with company record rules.
- dedicated list/form/search/actions for Permit Type, Unit Register, Vehicle
  License, Permit and Employee compatibility evidence.
- inherited enterprise UI for Vehicle, HR Employee, Contact, License Type and
  FleetOne Settings.
- renewal wizard.
- no controllers/public routes.
- no production demo business records.

## Final package count

The corrected production source contains **63 files**, including `docs/SOURCE_STATIC_VALIDATION.txt`. Digit-prefixed backup/history files, bytecode/cache artifacts, and `.ssh` repair scripts are excluded.

