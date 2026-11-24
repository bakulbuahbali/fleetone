# FleetOne Component — Feature Preservation Matrix

| Area | Original active capability | Corrected decision | Evidence |
|---|---|---|---|
| Category hierarchy | Present | KEEP_AND_HARDEN | Original fields/methods/XML IDs retained; search/list/form preserved. |
| Brand / manufacturer | Present | KEEP_AND_HARDEN | Original brand model and analytics retained. |
| Component model/specification | Present | KEEP_AND_HARDEN | Original model/product/UoM/spec fields and actions retained. |
| Component Template / Code | Present | KEEP_AND_HARDEN | Original template, serial/warranty/service policies retained; becomes canonical Component Code mapping. |
| Serialized Registry | Present | KEEP_AND_HARDEN | Original physical identity retained; lifecycle direct-write bypass closed. |
| Lifecycle Events | Present | KEEP_AND_HARDEN | Original event types/cost snapshots/integration pointer retained; history made immutable. |
| Warranty Policies | Present | KEEP_AND_HARDEN | Original policy limits/reminders retained; Registry expiry calculation honors policy/global rule. |
| Component Readings | Present | KEEP_AND_HARDEN | Original reading types/delta logic retained; Unit relation becomes historical snapshot; records immutable. |
| Attachments | Present | KEEP_AND_HARDEN | Original `ir.attachment` bridge and actions retained. |
| `fleet.vehicle` integration | Present | KEEP_AND_HARDEN | Original counts/actions retained; primary components converted from manual fields to derived registry values. |
| Stock bridge | Present | KEEP_AND_HARDEN | Original fields/method names retained; stock moves cannot directly mutate lifecycle. |
| Maintenance bridge | Present | KEEP_AND_HARDEN | Original fields/method names retained; physical registry required and Component Installer authority enforced. |
| Settings | Present | KEEP_AND_HARDEN | All original settings fields/methods retained; enterprise settings block added. |
| Duplicate component security groups/rules | Present defect | REWRITE_WITHOUT_FUNCTION_LOSS | Canonical roles active; old XML IDs preserved as compatibility groups/inactive rules. |
| Dogfooding production data | Present defect | DEFER_WITH_CONTRACT | File preserved but removed from manifest; no sample business records loaded in production. |
| Embedded Python cron code | Present defect | REWRITE_WITHOUT_FUNCTION_LOSS | Same cron XML IDs call model entry points. |
| Generic future-addon References | Present defect | REWRITE_WITHOUT_FUNCTION_LOSS | Reference method names retained; choices limited to declared standard/predecessor models. |
| Legacy `_sql_constraints` | 8 declarations | REWRITE | 0 legacy blocks remain; Odoo 19 `models.Constraint` used. |
| Vehicle-owned legacy Unit Component contracts | Handoff from completed Vehicle | MOVE_TO_NAMED_OWNER | `fleetone.vehicle.component.type` and `fleetone.vehicle.component` compatibility façades implemented here. |
| Install/Remove/Replace wizards | Commented/planned | KEEP_AND_HARDEN | Real controlled lifecycle wizards added. |
| Reporting/analysis views | Present | KEEP | Original analysis XML IDs/actions retained. |

`ORIGINAL_ACTIVE_FEATURE_LOSS: NONE` is a source/static preservation statement, not a runtime-completion claim.




