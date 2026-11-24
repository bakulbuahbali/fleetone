



# FleetOne Trip — Full Structural Inventory

## Baseline
The latest supplied composite contains **15** `fleetone_trip` file sections.
Two basenames begin with `0` and are excluded as backups; **13** active source
files remain. Active executable business logic is the Tracker bridge; the other
executable-looking files are tutorial scaffold/comments plus a structural design.

## Owned persistent models
1. `fleetone.trip` — controlled trip header/execution/KPI.
2. `fleetone.trip.tag` — shared/company trip tags.
3. `fleetone.trip.route` — reusable route master.
4. `fleetone.trip.route.stop` — ordered route template stops.
5. `fleetone.trip.stop` — execution stop evidence.
6. `fleetone.trip.line` — owner-neutral manifest/load evidence.
7. `fleetone.trip.expense` — bounded operational expense evidence/approval.
8. `fleetone.trip.inspection.template` — inspection checklist template.
9. `fleetone.trip.inspection.template.line` — checklist item.
10. `fleetone.trip.inspection` — posted pre/post-trip inspection history.
11. `fleetone.trip.inspection.line` — inspection result/finding.
12. `fleetone.trip.event` — immutable audit event.

## Transient models
`fleetone.trip.plan.wizard`, `.start.wizard`, `.end.wizard`, `.cancel.wizard`,
`.skip.stop.wizard`, `.reject.expense.wizard`.

## Predecessor extensions
- `fleet.vehicle`: Trip counters/current Trip navigation.
- `fleetone.driver`: Trip counters/current Trip navigation.
- `fleetone.assignment` / `.line`: downstream Trip navigation only.
- `fleetone.tracker.unit`: preserved Tracker bridge plus Trip navigation.
- `fleetone.vehicle.tickler`: protected Trip inspection provenance.

No predecessor source file is modified by the package. No #28+ model is owned or
referenced by executable dependency.




