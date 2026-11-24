
# FleetOne Assignment — Stable Downstream Contracts

Addon #26 is allowed to expose contracts to #27+ but never to depend on those
later addons.

## Canonical Assignment identities

Downstream consumers should use `fleetone.assignment`,
`fleetone.assignment.line`, immutable `fleetone.assignment.history`, and
canonical `fleetone.driver.assignment`. Unit identity stays `fleet.vehicle` and
Driver identity stays `fleetone.driver`.

## Published Driver #7 handoff preserved by #26

Fields preserved on `fleetone.driver.assignment`:
`active`, `company_id`, `driver_id`, `employee_id`, `is_current`, `name`,
`notes`, `start_datetime`, `start_hour_meter`, `start_odometer`, `state`,
`stop_datetime`, `stop_hour_meter`, `stop_odometer`, `vehicle_id`.

Methods preserved:
`_auto_close_previous_open_assignments`, `_check_dates`, `_check_overlaps`,
`_compute_is_current`, `_compute_state`, `action_close`, `action_reopen`,
`create`, `write`.

The public predecessor state remains `active` / `closed`, derived from
`stop_datetime`. Downstream addons must not assume a replacement `status`
field.

## Additive Assignment provenance

`assignment_id`, `assignment_line_id`, `source`, start/stop FleetOne locations,
and close reason identify whether a period belongs to the controlled Assignment
engine or the legacy/current-Driver bridge. These fields are evidence; they are
not an invitation for later addons to mutate lifecycle directly.

## Expected later consumers

- #27 Trip may link operational trips to Assignment/line/period IDs.
- #28 Payroll Time may compare approved/actual work time with Assignment periods.
- #29 Violation may identify which Driver/Unit period was current at event time.
- #30/#31 Tool Inventory/Tool own Tool Assignment; they may reference Assignment
  resources but #26 does not own their tables.
- #32+ Contract/Insurance/Compliance/Alerts/Reporting/Dashboard/Integration/
  Mobile/AI may consume stable IDs and evidence without redefining ownership.

