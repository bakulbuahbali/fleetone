

# FleetOne Repair — FleetWise Version 6 Parity

| FleetWise target | FleetOne Repair adaptation | Source status |
|---|---|---|
| Unlimited Repair Orders per Unit; inside or outside repair | `fleetone.repair.order` over canonical Unit Master, with inside/outside workflow | IMPLEMENTED |
| Four RO areas: General Info, Repair Codes, Labor/Vendor, Parts | explicit tabs/models and totals | IMPLEMENTED |
| Unit selection supplies Department/Location/Tax/Meter context | consumes Unit + FleetOne Base System Control + Meter evidence | IMPLEMENTED / OWNER-SAFE |
| Inside Repair requires Repair Location and stock source context | backend-required Repair Location; FleetOne default inventory source + explicit Part source | IMPLEMENTED / HARDENED |
| Outside Repair requires Vendor | qualified `fleetone.vendor` required by backend | IMPLEMENTED |
| Unlimited Repair Codes | unlimited `fleetone.repair.job` using shared `fleetone.pm.repair.code` | IMPLEMENTED |
| Repair Code provides Assembly, Cost Code, default instructions and Standard Time | shared Repair Code/Component/Cost authorities populate Job defaults | IMPLEMENTED |
| Tire procedure reminder | Repair Code extension exposes reminder/context; tire lifecycle stays #19 owner | IMPLEMENTED BOUNDARY |
| Unlimited mechanics/vendor charges per Repair Code | `fleetone.repair.labor`, canonical mechanic=`fleetone.driver`, outside vendor supported | IMPLEMENTED |
| Parts per Repair Code | `fleetone.repair.part`, FleetOne Inventory snapshot + Odoo Stock | IMPLEMENTED |
| Part issue/return evidence | Pending Picking states + Stock validation + immutable Inventory and RO transaction evidence | IMPLEMENTED / HARDENED |
| Tax Code applicability | labor/parts applicability and tax-inclusive semantics are respected | IMPLEMENTED |
| Due PM | load/create RO, Service Level package expansion, protected owner completion on completed linked jobs | IMPLEMENTED |
| Due Tickler | load/create RO, one finding per job, protected resolution on completed linked jobs | IMPLEMENTED |
| Close/Reopen | close wizard validates all work; manager reopen retains historical PM/Tickler/Stock/Meter evidence | IMPLEMENTED / HARDENED |
| RO Part Transaction | immutable `fleetone.repair.part.transaction` | IMPLEMENTED |
| RO Update Logging | immutable `fleetone.repair.update.log` | IMPLEMENTED |
| Vendor History | outside repair close appends idempotent vendor-owned Service/Repair history event | IMPLEMENTED |
| Repair History by Unit | Unit smart navigation | IMPLEMENTED |
| Default RO Note / repair mode/location defaults | reused from FleetOne Base System Control, not duplicated in Repair | IMPLEMENTED / OWNER-SAFE |
| Repair meter entry | uses Meter-owned `create_reading_from_source(..., source="repair")` | IMPLEMENTED / OWNER-SAFE |
| Workshop technician capacity | named owner `fleetone_workshop` #23 | DEFERRED WITH CONTRACT |
| Consolidated Maintenance History | named owner #24 | DEFERRED WITH CONTRACT |
| Recall campaign RO generation | named owner #25 | DEFERRED WITH CONTRACT |


