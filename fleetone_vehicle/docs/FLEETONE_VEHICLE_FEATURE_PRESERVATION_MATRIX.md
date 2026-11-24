



# FleetOne Vehicle Feature Preservation Matrix

| Business capability | Original source | Corrected treatment |
|---|---|---|
| Unit identity | `fleet.vehicle.unit_id` + parallel master | Canonical Base `fleetone_unit_id` on `fleet.vehicle`; controlled Change Unit ID |
| Unit master | `fleetone.vehicle.master` | MERGE into `fleet.vehicle`; managed Unit database identity is non-destructible by ordinary unlink |
| Unit type | original `unit_type` and FleetWise Unit scope | Keep as `fleetone_unit_type` on canonical `fleet.vehicle` |
| Department / location / class / status | duplicate-ish vehicle fields | Reuse Base canonical masters |
| Technical dimensions | duplicate generic fields | Reuse Base FleetWise fields |
| Condition | original master intent | Keep as `fleetone.vehicle.condition` |
| Fuel/meter baseline | original vehicle fields | Reuse Base baseline; history/replacement moved to `fleetone_meter` |
| Highway tax | original Unit tab intent | Reuse Base Highway Tax fields |
| Acquisition/disposal | original fields | Reuse Base + acquisition `fleetone.vendor` profile |
| Warranty/insurance summary | original fields | Reuse Base + insurer partner summary |
| UDF/notes | original intent | Reuse Base UDF/notes |
| Pictures | `fleetone.vehicle.picture` | Keep and harden with gallery/list/form/search |
| PDF files | legacy path/PDF intent | Use normal Odoo attachments now; classification/expiry moves to `fleetone_documents` |
| Cost visibility | no cohesive enterprise link | Smart button to completed `fleetone_cost` analytics |
| Partner reverse navigation | original partner reverse fields/action | Keep as partner smart button over canonical vehicle role fields |
| Security evidence | partial | Audit smart button + audited lifecycle/Unit ID events |
| Components | embedded engine | Move to `fleetone_component` |
| Meter history | embedded engine | Move to `fleetone_meter` |
| License/permit | embedded engine | Move to `fleetone_license` |
| PM schedule | embedded engine | Move to `fleetone_pm` |
| Ticklers | embedded engine | Move to `fleetone_tickler` |
| Tracker | embedded engine | Move to `fleetone_tracker` |
| Contract | embedded engine | Move to `fleetone_contract` |
| Tool link | embedded engine | Move to `fleetone_tool` |





