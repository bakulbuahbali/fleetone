# FleetOne Tool — Full Structural Inventory

## Ownership

- Addon: `fleetone_tool` #31.
- Predecessor ceiling: #30.
- Later dependencies: forbidden.
- Core247 dependency: forbidden.
- Serialized Tool owner: `fleetone_tool_inventory` #30.

## Owned persistent models

1. `fleetone.tool.kit`
2. `fleetone.tool.kit.line`
3. `fleetone.tool.assignment`
4. `fleetone.tool.assignment.line`
5. `fleetone.tool.assignment.event`

## Owned transient models

1. `fleetone.tool.quick.issue.wizard`
2. `fleetone.tool.add.wizard`
3. `fleetone.tool.return.wizard`
4. `fleetone.tool.missing.wizard`

## Predecessor extensions

- `fleetone.tool.inventory` — complete deferred assignment/kit relations and line-aware open-custody semantics.
- `fleetone.tracker.unit` — complete Tool Assignment handoff and preserve bridge payload.
- `hr.employee` — overdue/quick-issue navigation; #30 dynamic Tool bridge remains authoritative.
- `fleet.vehicle` — Tool Assignment/Kit/Quick Issue navigation.
- `fleetone.driver` — Tool custody navigation.
- `fleetone.assignment` — operational provenance navigation.
- `fleetone.trip` — trip provenance/navigation.
- `fleetone.workshop.order` — workshop provenance/navigation.

## Operational assets

- Viewer/User/Auditor/Manager/Administrator privilege chain.
- ACLs + company record rules.
- Tool Kit and Tool Assignment sequences.
- Overdue review activity + daily cron.
- Four independently browsable Search/List/Form sets plus inline Tool Kit requirements.
- Tool Assignment Kanban/Calendar/Pivot/Graph; custody-line Pivot/Graph.
- Four bounded operator wizards.
- QWeb Tool Custody / Handover report.
- Deterministic source validator, negative mutation validator and prepared runtime tests.
