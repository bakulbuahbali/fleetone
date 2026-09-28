# FleetOne License — Feature Preservation Matrix

| Original / handed-off feature | Corrected result |
|---|---|
| Rich License Type master | Reused from canonical addon #8; no duplicate model. |
| Permit Type master | Preserved and manager-governed. |
| Unit License / Permit model | Preserved as canonical combined Unit-document row. |
| Vehicle License handoff from #8 | Reclaimed as delegated specialization of Unit License. |
| Permit handoff from #8 | Reclaimed as delegated specialization of Unit License. |
| Old Employee License engine | Reconciled into a read-only compatibility index over #8 evidence; no duplicate persistence. |
| `fleet.vehicle` license summaries/actions | Preserved and merged with #8 handoff fields/actions. |
| old `fleetone_vehicle_master_id` | Same field name retained as read-only self alias to canonical `fleet.vehicle`; duplicate master rejected. |
| HR Employee summaries/actions | Preserved; create action now routes to canonical #8 Driver License. |
| 21 configuration fields / 10 methods | Preserved. |
| original lifecycle API | Preserved through compatibility wrappers over #8 lifecycle engine. |
| attachment/activity navigation | Preserved using `ir.attachment` and `mail.activity`. |
| expiry calculations and scheduled refresh | Preserved and hardened. |
| Unit/License Type immutability | Backend enforced after creation, matching FleetWise V6. |
| original commented controllers/templates | Rejected as non-functional scaffold; no public placeholder route shipped. |
| original broken ACL ID | Retained and safely repointed to the real combined Unit License model with read-only User rights. |
| legacy `_sql_constraints` | Replaced; zero remain in executable source. |

`ORIGINAL_ACTIVE_FEATURE_LOSS: NONE` means valid business contracts are
implemented, safely reconciled, or assigned an explicit owner. It does not mean
runtime execution has already passed.

