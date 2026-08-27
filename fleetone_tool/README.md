# FleetOne Tool — Odoo 19 Community

`fleetone_tool` is FleetOne addon **#31**. It owns the enterprise **Tool Kit** and formal **Tool Assignment / custody** workflow on top of the serialized Tool Inventory owned exclusively by `fleetone_tool_inventory` #30.

## Functional scope

FleetWise Version 6 separates Tool Kit, Tool Inventory and Tool Assignment. FleetOne keeps the same business separation while adapting it to Odoo 19 relational identities, backend-governed lifecycle and immutable evidence.

The addon provides:

- reusable Tool Kits for a generic role, Employee or Unit;
- exact serialized Tool references and descriptive kit requirements with required/minimum quantities;
- formal custody to an Employee and/or Unit, with optional Driver, operational Assignment, Trip and Workshop provenance;
- unlimited serialized Tool Inventory lines per custody document;
- Draft → Issued → Returned workflow plus controlled Draft cancellation;
- partial return without falsely closing the remaining issued Tools;
- damaged/unserviceable return routing to Tool Inventory Maintenance;
- governed Missing handling that moves the serialized Tool to Lost;
- immutable Tool Assignment Event evidence;
- expected-return / overdue monitoring and daily review activities;
- Quick Issue, Add Tools, Return Tools and Mark Missing operator wizards;
- professional Search/List/Form plus Kanban/Calendar/Pivot/Graph where operationally justified;
- real statusbar, header Action Buttons, Smart Buttons, Body Form actions and One2many row actions;
- printable Tool Custody / Handover report;
- multi-company ACLs/rules plus backend authorization.

## Model ownership

Owned by #31:

- `fleetone.tool.kit`
- `fleetone.tool.kit.line`
- `fleetone.tool.assignment`
- `fleetone.tool.assignment.line`
- `fleetone.tool.assignment.event`
- four transient operator wizards

Extended owner-safely:

- `fleetone.tool.inventory`
- `fleetone.tracker.unit`
- `hr.employee`
- `fleet.vehicle`
- `fleetone.driver`
- `fleetone.assignment`
- `fleetone.trip`
- `fleetone.workshop.order`

`fleetone_tool_inventory` #30 remains the sole owner of the serialized Tool asset lifecycle. #31 completes the exact deferred relation names `current_assignment_id`, `assignment_history_ids`, and `preferred_tool_kit_id`, and delegates Available/Assigned/Maintenance/Lost lifecycle changes to #30 hooks/actions rather than duplicating that engine.

## Preserved predecessor contracts

The Tracker-era Tool Kit public contract is preserved without loss: all published Tool Kit and Tool Kit Line fields/method names remain available. Tracker's deferred Tool Assignment bridge is completed with `tool_assignment_ids`, `tool_assignment_count`, `_compute_tool_assignment_count`, and `action_open_tool_assignments`. The active `_prepare_tool_bridge_payload()` remains available with the same meaning.

## Odoo 19 hardening

- no legacy `_sql_constraints`; database constraints use `models.Constraint`;
- no digit-prefixed backup basenames in the package;
- no dependency on #32 or later and no Core247 dependency;
- PostgreSQL identifiers are kept within 63 bytes; custom Many2many relations use short explicit names;
- Odoo 19 `<list>` syntax only; no legacy `<tree>`;
- Search views use plain `<group>` containers;
- state/evidence fields cannot be forged by direct RPC/import writes;
- immutable event evidence cannot be edited or deleted;
- UI visibility is never treated as authorization;
- no public tutorial controller, fake demo model or generic dynamic execution engine.

## Human-friendly source layout

Business responsibilities are separated into focused files: Tool Kit, Assignment header, serialized custody lines, immutable events, predecessor extensions, four wizards, security, views, reports, tests and deterministic validation. The structure is intended to be readable and manually maintainable.

## Validation boundary

The package includes deterministic source/static validation and prepared post-install runtime tests. A source/static PASS is **not** a claim that the user's Windows Odoo 19 database has already passed installation, upgrade, permission, workflow, report or cron runtime acceptance.

See `docs/` for Enterprise Development Guardrail Hard Gate 0–15, structural inventory, feature preservation, UI/UX, security, FleetWise parity and runtime acceptance.
