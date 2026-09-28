

# Source Compatibility Contract Matrix

Runtime preflight verifies all official 40 modules are installed and critical Quick owner models/methods/XML IDs resolve. Reporting execution follows `fleetone.reporting.report.action_run_report` → `fleetone.reporting.run.action_execute`; KPI refresh follows `fleetone.reporting.kpi.action_refresh_snapshot` / `refresh_snapshot`; Dashboard refresh follows `fleetone.dashboard.workspace.action_refresh_now`.

Critical Quick contracts additionally include Driver `action_activate`, Unit `action_fleetone_put_in_service`, Fuel/Fluid Validate + Reset-to-Draft, PM cancel, fixed owner-manager XML IDs and the canonical FleetOne root/default master XML IDs. Any mismatch is `SOURCE_INCOMPATIBLE` before business payload generation.



## Runtime relation hardening — 19.0.1.0.10

| Contract | Expected runtime relation | Status |
|---|---|---|
| `fleetone.fuel.ticket.driver_id` | `hr.employee` | PRELIGHT REQUIRED |
| `fleetone.driver.employee_id` | `hr.employee` | PRELIGHT REQUIRED |

Quick E5 must use `FND-DRIVER-EMPLOYEE-A` for Fuel Ticket `driver_id`. Numeric IDs from `fleetone.driver` are never interchangeable with `hr.employee` IDs.
### Odoo 19 Purchase Order Line UoM contract (19.0.1.0.16)

Quick Purchase preflight requires `purchase.order.line` fields `order_id`, `product_id`, `product_qty`, `product_uom_id`, `price_unit`, and `date_planned`. The `product_uom_id` relation must target `uom.uom`. Legacy `product_uom` is not accepted by the target Odoo 19 runtime and must fail static/negative guards before generation.


### Complete Quick runtime dependency closure (19.0.1.0.17)

Source Compatibility now consumes `fleetone.demo.quick.transaction.generator.source_contract_issues()` for all 15 E4 prerequisite buckets. Every declared payload field must exist on its runtime owner model before Generate. E4 repeats the check against the actual prerequisite dictionaries and rejects any unknown field before transactional record creation.

Quick also supplies deterministic explicit identities for the eight source models whose `create()` methods otherwise call mutable `ir.sequence` codes: Fuel Ticket, Fluid Ticket, Tire, Tickler, Tool Inventory, Tool Assignment, Assignment, and Trip. The deterministic Quick smoke path therefore does not depend on those production sequence counters. Production sequence configuration remains owned by its functional addon and is not fabricated by `fleetone_demo`.
## Quick acceptance internal-contract closure 19.0.1.0.19
Source Compatibility also requires the internal Demo Company scope service and Quick acceptance service contracts used by post-Generate validation/reset/rebuild. The generation payload remains the complete 15-bucket E4 closure with 8/8 explicit deterministic sequence-independent identities.





## 19.0.1.0.26 — Quick protected-child delete/access contract
Source Compatibility now validates all six Quick protected-child relations: Purchase Order Line→Purchase Order, Tickler Event→Tickler, Tool Event→Tool Inventory, Tool Assignment Event→Tool Assignment, Assignment History→Assignment, and Trip Event→Trip. Each relation must keep the exact parent comodel and `ondelete=cascade`. It also validates the narrow `fleetone_tickler.access_tickler_event_manager` bridge and current-user unlink access for every active Quick destructive root plus Tickler Event. This closes destructive ACL/rule incompatibility before the confirmation workflow.


