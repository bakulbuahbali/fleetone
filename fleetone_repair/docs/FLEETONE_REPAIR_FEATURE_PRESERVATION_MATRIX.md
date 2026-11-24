

# FleetOne Repair — Feature Preservation Matrix

| Baseline / recovered intent | Decision | Final handling |
|---|---|---|
| Active Tracker Repair bridge payload | KEEP_AND_HARDEN | preserved exactly; no key/name drift |
| Repair Order General Information | KEEP_AND_HARDEN | real persistent RO header and lifecycle |
| Repair Codes | MERGE_WITHOUT_LOSS | shared PM Repair Code authority; unlimited jobs |
| Assembly / Cost / instructions / standard time | MOVE_TO_NAMED_OWNER / REUSE | Component, Base Cost and PM Repair Code masters reused |
| Inside / Outside Repair | KEEP_AND_HARDEN | Repair Location vs qualified Vendor backend enforcement |
| Labor / Vendor | KEEP_AND_HARDEN | canonical Driver mechanics + vendor cost per Job |
| Parts | KEEP_AND_HARDEN | Part/Inventory/Odoo Stock authority, pending validation states |
| Due PM | KEEP_AND_HARDEN | Service Level package + owner-protected completion |
| Due Tickler | KEEP_AND_HARDEN | one finding per job + owner-protected resolution |
| Meter entry during repair close | MERGE_WITHOUT_LOSS | Meter public owner service, source=`repair` |
| FleetWise System Control defaults | MOVE_TO_NAMED_OWNER / REUSE | Base default mode/location/note and Inventory source reused |
| Tax calculation | KEEP_AND_HARDEN | labor/parts applicability + inclusive-tax handling |
| Close / Reopen | KEEP_AND_HARDEN | manager reopen; historical owner evidence retained |
| RO Part Transaction | KEEP_AND_HARDEN | immutable token-controlled evidence |
| RO Update Logging | KEEP_AND_HARDEN | immutable workflow/update evidence |
| Vendor History | MERGE_WITHOUT_LOSS | idempotent Vendor-owned service event on outside close |
| Unit/Vendor/Part/PM/Tickler navigation | KEEP_AND_HARDEN | professional smart/reverse buttons |
| Workshop capacity/technicians | DEFER_WITH_CONTRACT | owner #23 |
| Consolidated Maintenance History | DEFER_WITH_CONTRACT | owner #24 |
| Recall campaign | DEFER_WITH_CONTRACT | owner #25 |
| Tutorial public controllers/templates | REJECT_WITH_REASON | no Repair capability; unnecessary public surface |
| Legacy `_sql_constraints` | REWRITE | Odoo 19 `models.Constraint`; legacy count zero |
| Digit-prefix backups | REJECT_FROM_PRODUCTION_BASELINE | excluded from package |


