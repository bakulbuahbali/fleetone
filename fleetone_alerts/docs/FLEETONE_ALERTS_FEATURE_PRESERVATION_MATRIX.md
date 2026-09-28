# FleetOne Alerts — Feature Preservation Matrix

| Baseline / predecessor contract | Decision | Final treatment |
|---|---|---|
| Addon order #35; reminder/notification owner | KEEP_AND_IMPLEMENT | Cross-domain Alert Center above #1–#34; no #36+ dependency. |
| Tracker History `alerts_bridge_enabled` | KEEP EXACT | Same field name/default/help semantics retained. |
| Tracker History `alert_candidate_state` | KEEP EXACT | Same none/info/warning/critical compute contract. |
| Tracker History `alert_candidate_note` | KEEP EXACT | Same compute contract and messages retained. |
| `_compute_alert_candidate_state` | KEEP EXACT | Original dependency/decision logic retained. |
| `_compute_alert_candidate_note` | KEEP EXACT | Original message mapping retained. |
| `_prepare_alert_bridge_payload` | KEEP EXACT | All 11 original keys retained. |
| Tracker Unit `_prepare_alerts_bridge_payload` | KEEP EXACT | All 9 original keys retained. |
| Historical ACL XML ID | KEEP | Repointed to real Alert Event Operator ACL; no fake model remains. |
| Rule-based alerts/digest stated in original summary | KEEP_AND_HARDEN | Real Rule/Event/Channel/Subscription/Delivery/Execution/Digest engine. |
| PM, License, Fuel/Fluid/Meter, Recall, Tire etc. | REUSE OWNER | Read owner signals; never redefine source models/lifecycles. |
| Compliance generic alert handoff from #34 | KEEP_AND_COMPLETE | Consume Task/Finding/Incident attention and formal Certificate expiry without moving Compliance workflow. |
| Activity and Email delivery intent | KEEP_AND_HARDEN | Governed channel records + immutable delivery evidence + cooldown. |
| Dedup/throttling/subscription intent | KEEP_AND_HARDEN | Company/rule/source dedupe key, cooldown, scoped subscriptions. |
| Dashboard-like monitoring intent | ADAPT | Native Alert Center Kanban/Pivot/Graph; full KPI dashboard remains #37. |
| Commented tutorial controller/templates/demo | REJECT_WITH_REASON | No active business capability; no public fake route ships. |
| Digit-prefixed files | REJECT | User-declared backups; excluded and validator-enforced. |
| Legacy `_sql_constraints` | REWRITE | Odoo 19 `models.Constraint` + Python shared-scope checks. |
| Reporting/dashboard/integration/mobile/AI | DEFER_WITH_CONTRACT | #36–#40 consume Alerts; no reverse dependency. |

