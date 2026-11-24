



# FleetOne Vehicle Full Structural Inventory

## Original active source inventory

The active original addon (excluding basenames starting with a digit) has an objective AST/file inventory of **58 active files** (25 Python, 22 XML, 1 CSV), **37 primary persistent/transient/inherited model targets**, **481 field declarations**, **178 method declarations**, and **22 legacy `_sql_constraints` declaration blocks**. The complete per-model field/method/constraint ledger is in `FLEETONE_VEHICLE_ORIGINAL_CONTRACT_INVENTORY.md`.

It contains:

- one broad `fleet.vehicle` extension;
- extensions of `maintenance.equipment`, `maintenance.request`, `res.partner`, `stock.lot`, `stock.location`, `stock.picking`, `stock.move`;
- persistent vehicle-master/reference models for make/model/trim/class/body/fuel/transmission/drive/color/ownership;
- separate `fleetone.vehicle.master` operational identity;
- component, meter, PM, license, picture, tickler, tracker, contract and tool-link engines;
- Create New Meter and PM Create/Update wizards;
- a contract cron and many model-specific views.

That breadth is larger than addon #5 ownership in the project development order. Every model is therefore reconciled in the Master Model Registry rather than copied blindly.

## Corrected executable source

Persistent models owned here:

1. native `fleet.vehicle` extension — canonical Unit master, including Unit Type, condition, lifecycle and partner roles;
2. `fleetone.vehicle.condition` — Condition Code master;
3. `fleetone.vehicle.picture` — Unit picture gallery.

Inherited navigation extension:

- `res.partner` — reverse Unit smart-button navigation for owner/operator/lessor/insurer roles.

Transient model:

4. `fleetone.vehicle.change.unit.id.wizard` — controlled renumbering.

Predecessor executable integrations:

- Base: canonical Unit fields, status/class/department/location/PM group, tax/lifecycle/warranty/UDF foundation;
- Security: audit mixin and Security Audit navigation;
- Vendor: acquisition supplier profile;
- Cost: vehicle Cost Analytics smart button.

No executable reference to a later FleetOne addon exists.





