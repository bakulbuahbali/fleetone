
# FleetOne Tire Security

FleetOne Tire uses ACLs, allowed-company record rules, backend workflow authorization and private in-process capability tokens. Hidden buttons and readonly fields are usability controls only.

## Roles

- **Tire Viewer** — read Tire registry, positions, movements, flats, retreads and inspections; inherits the read contracts required from Inventory, Meter and Purchase.
- **Tire User** — inherits Viewer and FleetOne User; creates serialized Tires and executes controlled movement, flat, retread and inspection operations.
- **Tire Auditor** — read-only lifecycle/cost evidence.
- **Tire Manager** — maintains Definition/Manufacturer/Location codes, Tire Part metadata, Tire ID corrections, and controlled scrap/deletion of never-used records.

The legacy XML ID `access_fleetone_tire_fleetone_tire` is preserved but hardened to the real `fleetone.tire` model and Tire User role; it no longer grants unrestricted CRUD to every internal user.

## Evidence immutability

`fleetone.tire.move` cannot be written, deleted or duplicated. Posted `fleetone.tire.flat`, `fleetone.tire.retread` and `fleetone.tire.inspection` records are immutable except for Note. Tire placement, mileage baselines and scrap evidence cannot be directly edited by normal UI/RPC writes.

## Internal capability tokens

Private object tokens protect internal Tire placement writes, immutable movement creation, event posting and atomic rotation. Tokens are Python object identities and are not guessable context strings from RPC.

## Automatic Meter synchronization

A user authorized to post FleetOne Meter evidence should not need Tire UI permission merely for automatic mileage synchronization. The Meter hook performs a narrowly scoped `sudo().with_company(vehicle.company_id)` checkpoint after the authoritative Meter post succeeds. It does not expose a user-callable stock or Tire mutation bypass.

## Multi-company

All Tire-owned persistent records use `company_id` and record rules constrained to `company_ids`. Cross-company Tire/Definition/Manufacturer/Location/Vendor/Unit/Purchase relationships are rejected by backend validation.

