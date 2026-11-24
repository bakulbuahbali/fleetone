
# FleetOne Contract — Feature Preservation Matrix

| Baseline intent | Decision | Corrected result |
|---|---|---|
| Contract addon #32 after Tool #31 | KEEP | No #33+ dependency |
| FleetWise Contract Code on Unit | KEEP_AND_HARDEN | Primary Contract coverage + computed Unit Contract Code |
| Existing `fleetone.vendor.contract` | KEEP_OWNER | Add `master_contract_id`; no duplicate/replacement ownership |
| Tracker `contract_bridge_*` fields | KEEP | Preserved exactly, formal link additive |
| Tracker `_prepare_contract_bridge_payload()` | KEEP | Original payload keys preserved |
| Tracker `action_prepare_contract_bridge()` | KEEP | Original semantics retained |
| Contract type/stage/scope/SLA/renewal intent | KEEP_AND_IMPLEMENT | Focused enterprise models/workflow/UI |
| Tutorial controller/demo scaffold | REJECT_WITH_REASON | Non-business scaffold not shipped |
| Digit-prefixed backups | REJECT | Excluded from package |
| Legacy `_sql_constraints` | REWRITE | `models.Constraint` only |

