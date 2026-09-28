# FleetOne Insurance — FleetWise V6 Parity Matrix

FleetWise Documentation Version 6 is the functional direction; FleetOne adapts it to Odoo relational identities, auditability and protected workflow.

| FleetWise / FleetOne intent | #33 adaptation | Status |
|---|---|---|
| Insurance belongs to Unit lifecycle | Policy has unlimited time-bounded Unit Coverage; Unit remains `fleet.vehicle` | IMPLEMENTED OWNER-SAFE |
| Policy identity / insurer / period / value | formal Policy header + insurer/broker + external policy number + insured value + period | IMPLEMENTED |
| Coverage and deductibles | Coverage master + policy-specific limits/deductibles/effective periods | IMPLEMENTED |
| Premium | schedule/installment evidence with paid marker/reference | IMPLEMENTED; NO ACCOUNTING POSTING |
| Renewal | notice date, expiry activity/cron and controlled renewal draft | IMPLEMENTED |
| Endorsement | add/remove Unit/Coverage, insured-value/period change with approval/apply evidence | IMPLEMENTED |
| Vehicle claim | Claim case linked to Policy and covered Unit | IMPLEMENTED |
| Claim lifecycle | Draft→Submitted→Survey→Approved/Rejected→Paid→Closed | IMPLEMENTED/HARDENED |
| Claim costs / insurer settlement | structured cost rows + approved/paid evidence and reference | IMPLEMENTED; NO PARALLEL GL |
| Repair and operational context | Repair/Driver/Assignment/Trip/Tracker/location provenance | IMPLEMENTED OWNER-SAFE |
| Documents | uses `fleetone.document` evidence rather than filesystem path engine | IMPLEMENTED OWNER-SAFE |
| Browse/search/report | Odoo Search/List/Form/Kanban/Calendar/Pivot/Graph + QWeb | ODOO 19 ADAPTATION |
| Compliance/Alerts/Reporting | later #34+ owners consume stable Insurance evidence | DEFERRED WITH CONTRACT |

