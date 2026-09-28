# FleetOne PM — Feature Preservation Matrix

| Original / predecessor intent | Decision | Final treatment |
|---|---|---|
| Active Tracker PM payload | KEEP_AND_HARDEN | Exact eight-key `_prepare_pm_bridge_payload()` preserved; Due PM count/action added |
| Active manifest PM Group/Template | KEEP_AND_HARDEN | Base PM Group extended with `fleetone.pm.group.line` templates |
| Active manifest Unit Schedule | KEEP_AND_HARDEN | Canonical `fleetone.vehicle.pm.schedule` rebuilt under owner #20 |
| Active manifest Due Board | KEEP_AND_HARDEN | live Due Soon/Due/Overdue Search/List/Kanban |
| Active manifest Reminder | KEEP_AND_HARDEN | idempotent To Do generation only when a PM Owner is assigned |
| Active manifest RO/WO bridge | DEFER_WITH_CONTRACT | no later executable reference; `get_service_package_payload()` + capability-protected `complete_from_owner()` exported |
| Vehicle-era Unit PM Schedule identity | MOVE_TO_NAMED_OWNER | recreated in `fleetone_pm` with original scheduling semantics |
| Unit ID + Repair Code immutability | KEEP_AND_HARDEN | backend identity lock plus referenced Repair Code/template identity lock |
| Vehicle-era `mark_pm_done` | KEEP_AND_HARDEN | preserved method now creates immutable completion evidence and reschedules |
| FleetWise Last Service entry after Create/Update | KEEP_AND_HARDEN | dedicated historical baseline wizard creates immutable `baseline` evidence without faking current work |
| Base `fleetone.pm.group` | MERGE_WITHOUT_LOSS | remains the one PM Group master; no duplicate group model |
| Create/Update PM Schedule utility | MOVE_TO_NAMED_OWNER | synchronization wizard creates/updates/suspends without deleting history; Unit auto-generation works even when Unit creator has no PM role |
| Meter replacement PM carry intent | KEEP_AND_HARDEN | lifetime-effective Meter continuity; explicit continuity check/navigation |
| Service Level hierarchy | KEEP_AND_HARDEN | same-Unit/same-PM-Group equal-or-higher numeric levels form a service package |
| Broad tutorial ACL XML ID | KEEP_AND_HARDEN | XML ID preserved on canonical schedule, dedicated PM User, no unlink |
| Generic tutorial controllers/templates/demo/model | REJECT_WITH_REASON | no business feature; removed |
| Legacy `_sql_constraints` | REWRITE | Odoo 19 `models.Constraint`; final active Python contains zero `_sql_constraints` |

`ORIGINAL_ACTIVE_FEATURE_LOSS: NONE` is a source-preservation statement, not a runtime-pass claim.

