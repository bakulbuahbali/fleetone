
# FleetOne Assignment — Full Structural Inventory

## Source and ownership boundary

- Addon: `fleetone_assignment` — #26.
- Runtime dependency direction: Odoo standard + FleetOne predecessors only; no #27+ dependency.
- Corrected package inventory: **65 files** excluding caches/backups.
- Python: **24**; XML: **21**; CSV: **1**.
- Active ACL rows: **25**.
- XML IDs: **91 unique / 91 total**.
- Digit-prefixed basenames: **0**.
- Legacy `_sql_constraints`: **0**.
- Prepared runtime test methods: **32**.

## Owned persistent models

1. `fleetone.assignment` — operational header and protected lifecycle.
2. `fleetone.assignment.line` — Unit/Driver resource line and effective period.
3. `fleetone.assignment.history` — immutable event evidence.
4. `fleetone.driver.assignment` — canonical Driver #7 handoff / Unit–Driver history.
5. `fleetone.assignment.stage` — readable workflow-stage configuration.
6. `fleetone.assignment.type` — assignment classification.
7. `fleetone.assignment.policy` — explicit policy controls; no arbitrary eval.
8. `fleetone.assignment.rule` — deterministic Driver candidate selection.

## Owned transient models

1. `fleetone.assignment.quick.assign.wizard`.
2. `fleetone.assignment.reassign.wizard`.
3. `fleetone.assignment.close.wizard`.

## Predecessor extensions

- `fleet.vehicle`: Assignment counts/current Assignment and completion of Driver #7 current-Driver period lifecycle.
- `fleetone.driver`: Assignment/period navigation.
- `hr.employee`: Assignment navigation.
- `res.partner`: operational Assignment navigation.
- `fleetone.tracker.unit`: active Tracker bridge retained plus Assignment navigation.

## Driver #7 exact handoff

The predecessor contract is not reduced. The following original fields remain:
`active`, `company_id`, `driver_id`, `employee_id`, `is_current`, `name`,
`notes`, `start_datetime`, `start_hour_meter`, `start_odometer`, `state`,
`stop_datetime`, `stop_hour_meter`, `stop_odometer`, `vehicle_id`.

The following original methods remain:
`_auto_close_previous_open_assignments`, `_check_dates`, `_check_overlaps`,
`_compute_is_current`, `_compute_state`, `action_close`, `action_reopen`,
`create`, `write`.

Assignment adds provenance/location/close-reason fields to those same rows. It
does not create a replacement Driver-assignment table.

## UI / security / operations assets

- Main Assignment: Search/List/Form/Kanban/Calendar.
- Assignment Line: Search/List/Form/Pivot/Graph.
- Every other owned persistent model: Search/List/Form.
- Real statusbar and lifecycle actions; smart buttons, body actions, One2many row actions.
- Viewer/User/Auditor/Manager/Administrator role set, ACLs, company rules and backend guards.
- Two QWeb reports: Assignment Order and terminal Handover.
- Sequence for Assignment and separate short sequence for Unit–Driver periods.
- SLA review activity/cron.
- Static guardrail plus prepared post-install runtime suite.

