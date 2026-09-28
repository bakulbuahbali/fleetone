# FleetOne License & Certification — Master Model Registry

| Model / extension | Decision | Canonical owner | Rationale |
|---|---|---|---|
| `fleetone.license.cert.mixin` | **KEEP_AND_HARDEN** | `fleetone_license_cert` | Original shared lifecycle/expiry/activity contract retained; backend lifecycle authorization and daily refresh hardened. |
| `fleetone.certification.type` | **KEEP_AND_HARDEN** | `fleetone_license_cert` | Original certification classification retained with all active fields/methods. |
| `fleetone.driver.license` | **KEEP_AND_HARDEN** | `fleetone_license_cert` | Original addon #8 model plus Driver #7 handoff reconciled into one identity. |
| `fleetone.driver.certification` | **KEEP_AND_HARDEN** | `fleetone_license_cert` | General Driver certification register, including medical/training/safety/compliance outcomes. |
| `fleetone.driver.medical` | **DEFER_WITH_CONTRACT → RECLAIM** | `fleetone_license_cert` | Finished Driver #7 explicitly handed this model to addon #8; FleetWise includes physical/drug-screen evidence in certification scope. |
| `fleetone.driver.training` | **DEFER_WITH_CONTRACT → RECLAIM** | `fleetone_license_cert` | Finished Driver #7 handed certification/training evidence here; time-tracker transaction remains #28. |
| `fleetone.license.type` | **MOVE_TO_NAMED_OWNER / EARLY CANONICAL OWNER** | `fleetone_license_cert` | Driver License requires a License Type before addon #9 exists. The complete active #9 License Type contract (38 fields, 24 methods, 5 constraints) is reclaimed early here; addon #9 must reuse/extend it for Unit licensing. |
| `fleetone.driver` | **EXTEND_ONLY** | `fleetone_driver` | Canonical Driver master remains addon #7; addon #8 adds compliance navigation/status only. |
| `hr.employee` | **KEEP_AND_HARDEN extension** | Odoo HR + bridges | Original addon #8 fields/methods retained; additional Medical/Training navigation added. |
| `res.partner` | **KEEP_AND_HARDEN extension** | Odoo Contacts + bridges | Original licensing roles/count/action API preserved; vehicle counts are dynamic forward contracts, not a vehicle engine. |
| `fleet.vehicle` licensing extension | **MOVE_TO_NAMED_OWNER** | `fleetone_license` #9 | Vehicle licensing belongs to the next published addon; no reverse dependency from #8. |
| `fleetone.vehicle.license` | **MOVE_TO_NAMED_OWNER** | `fleetone_license` #9 | Unit/vehicle registration/licence engine is explicitly #9. |
| `fleetone.permit` | **MOVE_TO_NAMED_OWNER** | `fleetone_license` #9 | Unit/vehicle permit engine is explicitly #9. |
| `fleetone.license.cert.access.mixin` | **ADD** | `fleetone_license_cert` | Small reusable backend authorization helper used by license/cert/medical/training workflows. |
| `fleetone.license.cert.renewal.wizard` | **ADD** | `fleetone_license_cert` | Captures controlled renewal dates/reference/reason instead of allowing raw state edits. |

## Dependency consequences

- Addon #8 depends on finished `fleetone_driver` and no later FleetOne addon.
- `fleetone_documents` #10 will own the real document engine; `documents_document_id` remains a dependency-free integer handoff ID until that owner is built.
- `fleetone_payroll_time` #28 will own Driver Time; `time_id` remains a dependency-free integer handoff ID until then.
- `fleetone_license` #9 must import/extend `fleetone.license.type` and implement the three moved vehicle identities. Its old `fleetone.employee.license` overlaps #8 employee licensing and must be reconciled/migrated rather than run as a parallel engine.

