# FleetOne License & Certification — Original Contract Inventory

This document is the human-readable companion to `scripts/original_active_contract.json`.

## Active-source rule

Only files whose **basename does not begin with digit `0`** are authoritative implementation baseline. Digit-prefixed files are user backups/history and are excluded from both comparison counts and final packaging.

## Original active identities

### `fleetone.license.cert.mixin`

Shared expiry/lifecycle/document/activity API. All original fields and methods are retained. The corrected addon adds backend action-controlled lifecycle protection and a private non-serializable internal capability token.

### `fleetone.certification.type`

Certification classification/configuration master. Original category/scope/default result/default medical/reminder/provider/authority/training/medical-follow-up contracts are retained.

### `fleetone.driver.license`

Original addon #8 license record is kept and merged without loss with the explicit Driver #7 handoff contract. Driver identity, Employee bridge, type, numbers/references, issue/expiry, restrictions, costs, document evidence, compliance state and renewal actions remain available.

### `fleetone.driver.certification`

Original Driver Certification model is kept and hardened, including assessment result, medical status, training flags, score, fees, evidence and reminder operations.

### `hr.employee` extension

All original Driver License/Certification One2many/count/primary/compliance/action fields and methods are retained. Medical and Training navigation is added without replacing native HR identity.

### `res.partner` extension

All original licensing role flags, internal code/reference/notes, counts and action method names are preserved. Driver-side counts are live in addon #8. Vehicle-side counts/actions remain safe forward contracts for addon #9.

## Original vehicle-domain identities moved to addon #9

The original active addon #8 also contains:

- `fleetone.vehicle.license`
- `fleetone.permit`
- a licensing extension on `fleet.vehicle`

They are not executed in addon #8 because the published FleetOne order gives vehicle/unit licensing to `fleetone_license` (#9). Their disposition is `MOVE_TO_NAMED_OWNER`, not deletion.

## Driver #7 handoff contract

The finished Driver registry explicitly assigned these identities to addon #8:

- `fleetone.driver.license` — MOVE_TO_NAMED_OWNER
- `fleetone.driver.medical` — DEFER_WITH_CONTRACT
- `fleetone.driver.training` — DEFER_WITH_CONTRACT

All named fields and methods from those three handoffs are present in the corrected source and checked by `scripts/validate_manifest.py`.

## Addon #9 License Type collision resolved early

The active old addon #9 source defines `fleetone.license.type`. Driver License in #8 requires that type before #9 is installable. The corrected architecture therefore moves the complete shared License Type master forward into #8 rather than creating an illegal #8 → #9 dependency.

The following addon #9 active contract is preserved fail-closed:

- **38 fields**
- **24 methods**
- **5 Odoo 19 `models.Constraint` declarations**

Evidence is stored in `scripts/license_type_handoff_from_addon_9.json`. When addon #9 is rebuilt, it must depend forward on #8 and extend/reuse this model.

## Rejected scaffold artifacts

The original comment-only scaffold controller/templates/views and nonexistent scaffold model do not represent a business feature. They are not shipped. The original scaffold ACL external ID is nevertheless retained as a compatibility external ID on a real read-only Driver License ACL.

## Acceptance statement

The deterministic validator reports zero missing kept fields and zero missing kept methods. Runtime remains a separate acceptance gate.

