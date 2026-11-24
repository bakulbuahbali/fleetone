
# FleetOne Reporting — Feature Preservation Matrix

| Baseline feature / intent | Decision | Final implementation |
|---|---|---|
| `fleetone.tracker.history.reporting_bridge_enabled` | KEEP_AND_HARDEN | Preserved; manager-only opt-out backend guard |
| `reporting_bucket_date` | KEEP | Same stored date-bucket semantics |
| `reporting_ready` | KEEP | Same closed + rate + bucket readiness contract |
| `_prepare_reporting_bridge_payload()` | KEEP | Calls Tracker `_prepare_earnings_summary_payload()` and preserves all seven Reporting additions |
| `action_push_to_reporting_bridge()` | KEEP_AND_HARDEN | Preserved; bridge rebuild is idempotent |
| Tracker Unit reporting payload | KEEP | Original nine keys preserved |
| `fleetone.tracker.rate.report.bridge` | KEEP_AND_HARDEN | Original model/fields/methods retained; actual revenue/variance and rebuild timestamp added |
| Original bridge incremental update | REWRITE_WITHOUT_LOSS | Recomputed per bucket so repeated push cannot double-count |
| Historical ACL XML ID | KEEP_AND_HARDEN | `access_fleetone_reporting_fleetone_reporting` retained and bound to real Report Catalog read access |
| KPI snapshot/trends design intent | KEEP_AND_COMPLETE | Fixed KPI catalog + immutable snapshots + graph/pivot |
| Report registry design intent | KEEP_AND_COMPLETE | `fleetone.reporting.report` catalog |
| Saved filters | KEEP_AND_COMPLETE | `fleetone.reporting.saved.filter` |
| Time/unit/driver filtering | MERGE_WITHOUT_LOSS | Generic governed Run Wizard + saved filters, shared by every report type |
| Unit/RO/PM/Fuel/Inventory/Tire/Tracker/Tool/Vendor/Employee analytics | KEEP_AND_EXPAND | 33 fixed adapters cover all major predecessors through #35 |
| QWeb/PDF | KEEP_AND_COMPLETE | Enterprise Run Summary report |
| XLSX optional | DEFER_WITH_CONTRACT | Native CSV is implemented without external dependencies; XLSX remains optional for a future dedicated exporter |
| Dashboard client action/OWL | MOVE_TO_NAMED_OWNER | #37 `fleetone_dashboard`; #36 publishes stable facts/KPI snapshots and native graph/pivot surfaces |


