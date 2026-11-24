# FleetOne Payroll Time — Model Ownership

## Owned by addon #28

- `fleetone.payroll.period`
- `fleetone.payroll.time.line`
- `fleetone.driver.time`
- `fleetone.payroll.reason`
- `fleetone.payroll.productivity`
- `fleetone.payroll.event`
- three transient Payroll Time wizards

`fleetone.driver.time` is intentionally owned here because Driver #7 explicitly deferred payroll/time-tracker records to #28 while preserving the handoff contract.

## Consumed, never re-owned

- Driver/Employee identity: `fleetone.driver`, `hr.employee`.
- Unit: `fleet.vehicle`.
- Repair execution and labor: `fleetone.repair.order`, `fleetone.repair.job`, `fleetone.repair.labor`.
- Workshop execution: `fleetone.workshop.time.entry`.
- Assignment: `fleetone.assignment`, `fleetone.assignment.line`, `fleetone.driver.assignment`.
- Trip: `fleetone.trip`.
- Tracker: `fleetone.tracker.unit`.
- Training: `fleetone.driver.training` remains License Cert #8 owner; #28 only owns target Time Tracker mutation.

## Boundary rules

Payroll Time never updates Repair Labor, Workshop Time, Trip, Assignment, Tracker status/location, Driver employment lifecycle, or Training lifecycle. It reads those records or adds scoped navigation. Payroll cost is operational estimate evidence only and does not create payslips/accounting entries.

