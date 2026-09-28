# FleetOne License & Certification — Feature Preservation Matrix

| Baseline / handoff capability | Decision | Corrected evidence |
|---|---|---|
| Reusable license/cert expiry lifecycle | KEEP_AND_HARDEN | Original mixin fields/methods retained; controlled state actions, private internal token, daily time-based refresh and renewal wizard added. |
| Certification Type | KEEP_AND_HARDEN | All original fields/methods/constraint retained; enterprise list/form/search completed. |
| Shared License Type | EARLY CANONICAL OWNER | Complete active addon #9 License Type contract (38 fields, 24 methods, 5 constraints) preserved in #8 to avoid reverse dependency/duplicate master. |
| Driver License | KEEP_AND_HARDEN | Original addon #8 fields/methods retained plus all Driver #7 license fields/methods reconciled. |
| Driver Certification | KEEP_AND_HARDEN | Original certification outcome, medical status, scope, fees, evidence, crons and actions retained. |
| Driver Medical | RECLAIM | Original 17 fields + 5 methods from Driver handoff restored; real medical result workflow and evidence UI added. |
| Driver Training | RECLAIM | Original 17 fields + 14 methods restored; completion/cancel workflow, evidence and deferred Time bridge preserved. |
| HR Employee license/cert navigation | KEEP_AND_HARDEN | Original HR extension copied intact and extended for Medical/Training. |
| Partner licensing roles | KEEP_AND_HARDEN | Original role fields and action names retained; Driver counts real now, vehicle counts dynamically activate only when #9 exists. |
| Vehicle License | MOVE_TO_NAMED_OWNER | Explicitly reserved for `fleetone_license` #9; not silently lost or reverse-depended. |
| Vehicle Permit | MOVE_TO_NAMED_OWNER | Explicitly reserved for `fleetone_license` #9. |
| Fleet Vehicle license bridge | MOVE_TO_NAMED_OWNER | Explicitly reserved for `fleetone_license` #9. |
| Scaffold controller/model/templates | REJECT_WITH_REASON | Comment-only Odoo scaffold with nonexistent `fleetone_license_cert.fleetone_license_cert`; no business capability. Not shipped. |
| Original scaffold ACL ID | KEEP_COMPATIBILITY | `access_fleetone_license_cert_fleetone_license_cert` preserved but safely repointed to real Driver License read access. |
| Later Documents integration | DEFER_WITH_CONTRACT | No #10 dependency; integer handoff preserved. |
| Later Time Tracker integration | DEFER_WITH_CONTRACT | No #28 dependency; training helper detects later model dynamically. |

`ORIGINAL_ACTIVE_FEATURE_LOSS: NONE` means every active business contract is implemented here or explicitly assigned to its published named owner. It does not claim later owner runtime completion.

