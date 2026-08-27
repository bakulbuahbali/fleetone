# FleetOne Integration — Feature Preservation Matrix

| Baseline / predecessor contract | Decision | Final treatment |
|---|---|---|
| Addon order #38 API/webhook owner | KEEP_AND_IMPLEMENT | Integration transport layer above #1–#37; no #39/#40 reverse dependency. |
| Tracker Unit `_prepare_external_integration_payload()` | KEEP EXACT | Method and all 10 original keys retained. |
| Tracker Rate 5 external fields | KEEP EXACT | Same field identities retained on predecessor model. |
| `_prepare_external_rate_payload()` | KEEP EXACT | Still composes predecessor `_prepare_rate_export_payload()` and adds original 3 external keys. |
| Historical ACL XML ID | KEEP | Repointed to real Event Viewer ACL. |
| Tutorial controllers/views/demo/fake model | REJECT_WITH_REASON | No executable FleetOne business capability. |
| Digit-prefixed files | REJECT | User-declared backups, validator enforced. |
| External GPS/IoT | KEEP_AND_HARDEN | Authenticated Telemetry Device/Message evidence; no fabricated Tracker Transfer. |
| Meter external readings | REUSE_OWNER | Call Meter public service with `source='api'`. |
| Fuel Pump interface transport | REUSE_OWNER | Resolve Fuel-owned Pump/Tank; create Draft Pump Import Fuel Ticket only. |
| Vendor future connector hook | KEEP_AND_COMPLETE | `_integration_sync_record()` queues fixed Vendor outbound profiles. |
| PO/Receipt EDI | KEEP_AND_HARDEN | Integration metadata only; owner workflow remains Purchase/Stock. |
| Alerts/Reporting/Dashboard publication | REUSE_OWNER | Controlled fixed outbound publication, no lifecycle/evidence mutation. |
| Arbitrary integration model/code config | REJECT | Fixed adapters and fixed transforms only. |
| Legacy `_sql_constraints` | REWRITE | Odoo 19 `models.Constraint`. |
| Mobile/AI | DEFER_WITH_CONTRACT | #39/#40 consume Integration; #38 never depends on them. |
