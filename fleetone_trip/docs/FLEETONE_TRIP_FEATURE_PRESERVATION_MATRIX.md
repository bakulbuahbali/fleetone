



# FleetOne Trip — Feature Preservation Matrix

| Baseline intent | Decision | Corrected implementation |
|---|---|---|
| Trip is addon #27 | KEEP_AND_IMPLEMENT | Canonical `fleetone.trip` execution engine. |
| Tracker `_prepare_trip_bridge_payload` | KEEP | Same method/payload semantics retained. |
| Historical Trip ACL XML ID | KEEP | `access_fleetone_trip_fleetone_trip` points to real Trip User ACL. |
| Trip route / stops | KEEP_AND_HARDEN | Route master + route stop + execution stop lifecycle. |
| Trip lines/load | KEEP_WITH_BOUNDARY | Generic manifest; Stock ownership is not pulled backward. |
| Trip expenses | KEEP_WITH_BOUNDARY | Operational evidence + approval only; no accounting posting. |
| Pre/post-trip inspections | KEEP_AND_HARDEN | Posted history, checklist, meter snapshots, fail findings. |
| Inspection finding → maintenance | KEEP_WITH_OWNER | Canonical Tickler creation only with Tickler User permission and Repair Code. |
| Trip events/KPI | KEEP_AND_HARDEN | Immutable event log + distance/time/delay/on-time metrics. |
| Plan/start/end wizards | KEEP_AND_HARDEN | Real governed transient workflows. |
| Mass Stock assignment | DEFER_WITH_CONTRACT | No reverse dependency on logistics ownership. |
| GPX/CSV route import | DEFER_WITH_CONTRACT | No speculative external parser/library. |
| Portal/API/mobile | DEFER_WITH_CONTRACT | Later Integration/Mobile owners; no public controller. |
| Map JS | DEFER_WITH_CONTRACT | No external map dependency fabricated. |
| XLSX | DEFER_WITH_CONTRACT | Reporting #36 is downstream owner. |
| Tutorial controllers/demo | REJECT_WITH_REASON | Scaffold, not business capability. |
| Digit-prefixed files | REJECT | Backups excluded and validator-enforced. |
| `_sql_constraints` | REWRITE | `models.Constraint` only. |




