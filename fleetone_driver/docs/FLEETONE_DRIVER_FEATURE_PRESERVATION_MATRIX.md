

# FleetOne Driver — Feature Preservation Matrix

| Original capability | Original contract | Decision | Corrected evidence |
|---|---|---|---|
| Employee / Driver Master | `fleetone.driver` identity, employee code, partner/employee links | KEEP_AND_HARDEN | All 17 original fields + 8 original methods preserved; controlled lifecycle and audit added. |
| Driver Code | auto create/normalize/unique per company | KEEP_AND_HARDEN | Uses existing FleetOne driver sequence; Odoo 19 `models.Constraint`; stable after Draft. |
| Mechanic role | mechanic flag + RO billing rate | KEEP_AND_HARDEN | Preserved on Driver and HR bridge; negative rate blocked. |
| Employment status | employee no., hire/terminate, emergency contact | KEEP_AND_HARDEN | Preserved; real status lifecycle + immutable history added. |
| Notes | single internal note | KEEP_AND_HARDEN | Legacy text retained plus unlimited structured dated notes. |
| Unit / current driver | partner bridge to Odoo `fleet.vehicle.driver_id` | KEEP_AND_HARDEN | Driver smart button + vehicle bridge; same-company/eligibility enforcement. |
| HR Employee bridge | 11 fields + 8 methods | KEEP_AND_HARDEN | All original contracts retained; explicit create/sync actions; no sudo identity manufacture. |
| Contact bridge | 4 fields + 8 methods | KEEP_AND_HARDEN | All original contracts retained; manager-controlled rebind/create. |
| Rule helper | 39 helper methods | KEEP_AND_HARDEN | Copied from active baseline unchanged as API contract. |
| License | driver license table | MOVE_TO_NAMED_OWNER | `fleetone_license_cert` #8 already owns the driver-license identity. |
| Medical / certification | medical record | DEFER_WITH_CONTRACT | Reconcile into `fleetone_license_cert` #8; FleetWise certification scope. |
| Training | training record | DEFER_WITH_CONTRACT | Reconcile into `fleetone_license_cert` #8. |
| Documents | type + document tables | DEFER_WITH_CONTRACT | Owned by `fleetone_documents` #10. |
| Assignment | driver/unit assignment history | DEFER_WITH_CONTRACT | Owned by `fleetone_assignment` #26; Driver supplies current-driver bridge and safe hook. |
| Payroll / time tracker | driver time table | DEFER_WITH_CONTRACT | Owned by `fleetone_payroll_time` #28. |
| Traffic violations | violation + lines | MOVE_TO_NAMED_OWNER | `fleetone_violation` #29 owns the same identities. |
| Mail thread helper | FleetOne mail-thread mixin | MOVE_TO_NAMED_OWNER | Already moved to `fleetone_base`; Driver consumes Base audit/mail foundation rather than duplicate. |

`ORIGINAL_ACTIVE_FEATURE_LOSS: NONE` means every active source capability is either implemented in its canonical Driver scope or explicitly preserved for a named owner. It does **not** mean later owner addons are already runtime-complete.



