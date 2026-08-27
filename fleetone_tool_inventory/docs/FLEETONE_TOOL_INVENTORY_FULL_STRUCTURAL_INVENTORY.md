# FleetOne Tool Inventory — Full Structural Inventory

## Owned persistent models
1. `fleetone.tool.inventory` — canonical serialized/high-value Tool asset.
2. `fleetone.tool.category` — inspection/calibration/criticality policy master.
3. `fleetone.tool.movement` — immutable posted storage movement.
4. `fleetone.tool.inspection` — governed inspection header.
5. `fleetone.tool.inspection.item` — checklist detail.
6. `fleetone.tool.calibration` — governed calibration evidence.
7. `fleetone.tool.physical.count` — serialized physical count header.
8. `fleetone.tool.physical.count.line` — count detail.
9. `fleetone.tool.event` — immutable audit event.

## Owned transient models
1. `fleetone.tool.move.wizard`
2. `fleetone.tool.inspection.wizard`
3. `fleetone.tool.calibration.wizard`

## Predecessor extensions
- `hr.employee` — complete Tracker Tool handoff and Tool Inventory navigation.
- `fleet.vehicle` — Tool Inventory count/navigation.
- `fleetone.tracker.unit` — Tool Inventory count/navigation/payload bridge.

## Explicit downstream ownership
Addon #31 `fleetone_tool` owns `fleetone.tool.kit`, Tool Kit lines and formal Tool Assignment. #30 intentionally does not define those persistent identities.
