# FleetOne License — Master Model Registry

| Model / contract | Decision | Canonical owner | Rationale |
|---|---|---|---|
| `fleetone.license.mixin` | **KEEP_AND_HARDEN** | `fleetone_license` adapter over #8 lifecycle | Preserves original #9 API while reusing the canonical lifecycle instead of cloning it. |
| `fleetone.license.type` | **MOVE_TO_NAMED_OWNER / REUSE** | `fleetone_license_cert` #8 | Complete old #9 License Type contract was intentionally moved early to #8; #9 only extends it. |
| `fleetone.permit.type` | **KEEP_AND_HARDEN** | `fleetone_license` | Canonical Unit Permit Type master. |
| `fleetone.unit.license` | **KEEP_AND_HARDEN** | `fleetone_license` | Canonical combined FleetWise Unit License & Permit row. |
| `fleetone.vehicle.license` | **MOVE_TO_NAMED_OWNER → RECLAIM** | `fleetone_license` | Explicit #8 handoff; specialized registration/license record delegated to Unit License master. |
| `fleetone.permit` | **MOVE_TO_NAMED_OWNER → RECLAIM** | `fleetone_license` | Explicit #8 handoff; specialized permit record delegated to Unit License master. |
| `fleetone.employee.license` | **MERGE_WITHOUT_LOSS** | canonical evidence in `fleetone_license_cert`; read-only adapter here | Prevents parallel employee compliance engines while preserving old #9 browse/search identity. |
| `fleet.vehicle` licensing extension | **KEEP_AND_HARDEN + RECLAIM** | Odoo `fleet.vehicle` + #9 | Odoo vehicle remains the sole Unit master; #9 adds regulatory navigation and summaries. |
| `fleetone.vehicle.master` link | **REJECT_WITH_REASON / COMPATIBILITY ALIAS** | Odoo `fleet.vehicle` | A second Unit master is forbidden. Old field name resolves read-only to the same vehicle. |
| `hr.employee` extension | **KEEP_AND_HARDEN** | Odoo HR + #8/#9 bridge | Original summary/action API reads canonical #8 evidence. |
| `res.partner` Unit licensing integration | **ADD/EXTEND** | Odoo Contacts + #8 roles | Reuses issuer/authority/vendor/owner roles already introduced by #8. |
| `res.config.settings` extension | **KEEP_AND_HARDEN** | `fleetone_license` | Original 21-setting contract retained. |
| renewal wizard | **ADD** | `fleetone_license` | Captures dates, number, amount and reason for controlled renewal. |
| digital document engine | **DEFER_WITH_CONTRACT** | `fleetone_documents` #10 | #9 uses `ir.attachment`; it does not create a duplicate Documents domain. |
| alerts/escalation engine | **DEFER_WITH_CONTRACT** | `fleetone_alerts` #35 | #9 owns expiry activities only; enterprise alert orchestration remains later. |
| compliance orchestration | **DEFER_WITH_CONTRACT** | `fleetone_compliance` #34 | #9 exposes regulatory status but does not become the cross-domain compliance engine. |

No active business contract is silently removed because another addon is richer.

