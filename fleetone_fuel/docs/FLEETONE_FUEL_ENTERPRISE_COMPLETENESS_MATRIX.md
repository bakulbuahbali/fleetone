


# FleetOne Fuel — Enterprise Completeness Matrix

| Area | Status | Evidence |
|---|---|---|
| Project identity | SOURCE_COMPLETE | standalone #15, Odoo 19 CE, no Core247 |
| Active-feature preservation | SOURCE_COMPLETE | preservation matrix; no valid intent silently lost |
| FleetWise parity | SOURCE_COMPLETE | Ticket/Post/Posted/Pump Interface/Pump/Tank/Update Tank/Type/Recover mapping |
| Model ownership | SOURCE_COMPLETE | ownership matrix, one Unit master |
| Fuel master models | SOURCE_COMPLETE | Type/Tank/Pump |
| Fuel transactions | SOURCE_COMPLETE | Ticket/Tank Receipt/Import/Recovery |
| MPG/GPH/anomaly | SOURCE_COMPLETE | sequential meter delta + configured ranges |
| Physical tank stock | SOURCE_COMPLETE | Odoo Stock authority |
| WAC | SOURCE_COMPLETE | protected Inventory Master cost service |
| Inventory evidence | SOURCE_COMPLETE | immutable Inventory Transaction `fuel` |
| Meter evidence | SOURCE_COMPLETE | `create_reading_from_source(... source='fuel')` |
| Documents | SOURCE_COMPLETE | typed Fuel scope/target |
| Security | SOURCE_COMPLETE | roles, ACL, company rules, backend guards/capabilities |
| Professional Form UX | SOURCE_COMPLETE | statusbars/actions/smart/body/O2M where semantically justified |
| Search views | SOURCE_COMPLETE | all browsed persistent Fuel models |
| List views | SOURCE_COMPLETE | enterprise operational/read-only evidence lists |
| Analysis/report | SOURCE_COMPLETE | Pivot/Graph + QWeb Fuel Ticket |
| Pump import | SOURCE_COMPLETE | safe CSV → Draft tickets + immutable audit |
| Later owners | SOURCE_COMPLETE | Purchase/Alerts/Reporting/Integration/Mobile deferred with contract |
| Legacy `_sql_constraints` | SOURCE_COMPLETE | zero production declarations |
| Human-friendly source | SOURCE_COMPLETE | domain-separated files and explicit workflows |
| Tests source | SOURCE_COMPLETE | tagged nontrivial contract suites prepared |
| Source/static validation | SOURCE_READY_FOR_RUNTIME | deterministic validator + AST/XML/CSV/compile checks |
| Windows Odoo install | RUNTIME_NOT_EXECUTED | must be run by user |
| Odoo tagged tests | RUNTIME_NOT_EXECUTED | must be run by user |
