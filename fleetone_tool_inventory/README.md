# FleetOne Tool Inventory — Odoo 19 Community

`fleetone_tool_inventory` is FleetOne addon **#30**. It owns the serialized/high-value Tool Inventory asset register and the evidence required to keep those assets operationally trustworthy: lifecycle, condition, storage movement, inspection, calibration, physical count and immutable audit history.

## FleetWise scope

FleetWise V6 Tool Tracker describes Tool Inventory as expensive tools/items that commonly have serial numbers, such as computers, meters, chain saws and blowers. Tool Assignment is a separate form that assigns unlimited Tool Inventory items and standard Tool Kits to an employee and/or Unit. FleetOne preserves that split: addon #30 owns **Tool Inventory**; addon #31 `fleetone_tool` owns **Tool Kit and formal Tool Assignment**.

## Enterprise capabilities

- canonical `fleetone.tool.inventory` serialized asset master;
- Draft → Available / Assigned / Maintenance / Lost / Retired governed lifecycle;
- serial, asset-tag and barcode identity plus manufacturer/model/specification;
- company-aware stock/operational storage and immutable movement history;
- inspection/checklist evidence, condition escalation and due dates;
- calibration evidence, provider/certificate/cost reference and due control;
- serialized physical count with controlled wrong-location correction;
- immutable Tool Event audit trail;
- FleetOne Vendor and Cost Code references without accounting ownership;
- Employee, Unit and Tracker smart navigation;
- QWeb Asset Card, identification label/barcode and Inventory Register;
- Search/List/Form/Kanban/Pivot/Graph where the business operation justifies it;
- Viewer/User/Auditor/Manager/Administrator security with backend authorization;
- daily overdue maintenance/calibration review activity.

## Tracker #11 predecessor handoff

Tracker explicitly moved `fleetone.tool.inventory` to addon #30 with **49 historical field names and 38 methods**. Three of those field names are relations to models owned by addon #31: `current_assignment_id`, `assignment_history_ids`, and `preferred_tool_kit_id`. They are preserved as named downstream contracts rather than faked with reverse dependencies. The remaining **46 owner-safe fields** (including standard `display_name`) and all **38 methods** are retained by #30.

Tracker also moved its `hr.employee` Tool bridge. All **14 fields and 30 historical methods** are retained. Assignment/Kit methods feature-detect addon #31 and return a clear operator notification while that downstream owner is absent.

## Odoo 19 hardening

- legacy `_sql_constraints` is forbidden; `models.Constraint` is used;
- digit-prefixed backup basenames are excluded;
- no dependency on `fleetone_tool` #31 or any later addon;
- no Core247 dependency;
- Odoo 19 `<list>` and direct modifier expressions only;
- search-view group containers are plain `<group>`;
- PostgreSQL identifiers are guarded to 63 bytes;
- inline One2many child fields/buttons are statically validated against their child comodel;
- immutable evidence uses a module-private non-serializable internal-operation token;
- narrow `sudo()` is restricted to owned immutable Movement/Event creation after explicit business validation.

## Runtime boundary

The package contains prepared Odoo runtime tests and deterministic source/static validators. It has **not** been installed in the user's Windows Odoo service/database by ChatGPT. Source/static PASS is not Windows install/upgrade/runtime PASS.
