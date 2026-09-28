# FleetOne Insurance — Feature Preservation Matrix

| Baseline / predecessor intent | Decision | Corrected treatment |
|---|---|---|
| Addon #33 owns Insurance Policy + Claims | KEEP_AND_IMPLEMENT | Full Policy/Claim domain implemented. |
| Active Tracker `_prepare_insurance_bridge_payload()` | KEEP EXACT | Same six payload keys and semantics preserved. |
| Historical ACL XML ID | KEEP | `access_fleetone_insurance_fleetone_insurance` retained as Policy User ACL. |
| Policy / Coverage / Premium / Endorsement design | KEEP_AND_HARDEN | Dedicated owner models and governed lifecycle. |
| Expiry / renewal reminder | KEEP_AND_HARDEN | stored renewal notice + daily cron/activity + renewal wizard. |
| Claim Draft→Submitted→Survey→Approved/Rejected→Paid/Closed | KEEP_AND_HARDEN | protected backend workflow + immutable events. |
| Vehicle insurance summary | REUSE / COMPLETE | `fleet.vehicle` remains Unit owner; #33 computes Primary Policy into predecessor summary fields. |
| Insurer/Broker partner | REUSE | `res.partner` remains identity; Insurance adds role metadata/KPI only. |
| Documents | REUSE | `fleetone.document` remains evidence owner; explicit Policy/Claim relations. |
| Purchase/account intent | REUSE WITH BOUNDARY | PO reference supported; no duplicate purchasing/accounting posting engine. |
| Contract | REUSE | `fleetone.contract` remains #32 owner; Insurance references it. |
| Compliance/Alerts/Reporting #34+ | DEFER_WITH_CONTRACT | no reverse dependency; stable Insurance evidence is exposed downstream. |
| Tutorial controller/demo/scaffold | REJECT_WITH_REASON | commented/nonfunctional Odoo scaffold is not business capability. |
| Digit-prefixed files | REJECT | user-declared backups excluded. |
| Legacy `_sql_constraints` | REWRITE | Odoo 19 `models.Constraint`. |

