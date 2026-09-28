
# FleetOne Supplies — Feature Preservation Matrix

| Original active intent / artifact | Decision | Corrected result |
|---|---|---|
| Addon identity `fleetone_supplies` | KEEP_AND_HARDEN | Real Odoo 19 owner addon, version `19.0.2.0.0`. |
| Employee supplies issue without Repair Order | KEEP_AND_IMPLEMENT | `fleetone.supplies.tx` requires active FleetOne Employee / Driver. |
| Optional vehicle context | KEEP_AND_HARDEN | Optional canonical `fleet.vehicle`; no Repair workflow. |
| Header + lines architecture | KEEP_AND_IMPLEMENT | Focused header and line models. |
| Inventory Stock bridge | KEEP_AND_HARDEN | Controlled Odoo Picking/Move; no direct Quant mutation. |
| Employee helper | MERGE_WITHOUT_LOSS | Canonical `fleetone.driver`, optional linked HR Employee, history smart button. |
| Vehicle helper | KEEP_AND_HARDEN | Canonical Unit history smart button. |
| Product helper | MERGE_WITHOUT_LOSS | Reuse Inventory-owned `fleetone.part`; history smart button. |
| Configuration | KEEP_AND_HARDEN | Company + `res.config.settings`; no duplicate config master. |
| Department / analytic tags | KEEP_AND_IMPLEMENT | Department/Cost Code on header; Cost/Analytic Tags on lines. |
| Chatter / activities | KEEP | Reuse `fleetone.inventory.document.mixin`. |
| Post wizard concept | MERGE_WITHOUT_LOSS | Guarded Post action; real Odoo Stock wizard is returned when Stock requires one. |
| Revert wizard marked optional | REJECT_WITH_REASON | FleetWise posted evidence is immutable; destructive revert is forbidden. |
| User/Manager/Auditor security | KEEP_AND_HARDEN | Dedicated Supplies Viewer/User/Auditor/Manager layered on Inventory roles. |
| List/Form/Search | KEEP_AND_IMPLEMENT | Enterprise header/line views. |
| Kanban | KEEP_AND_IMPLEMENT | Header Kanban for operational browsing. |
| Pivot/Graph analytics | KEEP_AND_IMPLEMENT | Line Pivot/Graph with quantity and controlled cost measures. |
| PDF Issue Note | KEEP_AND_IMPLEMENT | QWeb handover/issue evidence. |
| Tests | KEEP_AND_IMPLEMENT | 32 prepared post-install test methods + deterministic source validator. |
| Historical ACL XML ID | KEEP | Repointed to canonical Supplies header User ACL. |
| Commented public controller/templates | REJECT_WITH_REASON | No business capability; avoids unnecessary public attack surface. |
| Generic tutorial demo | REJECT_WITH_REASON | No meaningful FleetWise demo contract; avoids false production data. |
| Digit-prefixed backups | REJECT_BY_BASELINE_RULE | Excluded from production package. |
| Legacy `_sql_constraints` | REWRITE | Odoo 19 `models.Constraint`; zero legacy blocks. |

`ORIGINAL_ACTIVE_FEATURE_LOSS: NONE` means every meaningful active business intent is implemented, merged without loss, or explicitly rejected/moved with a named reason. It is not a runtime claim.

