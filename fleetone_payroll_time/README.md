# FleetOne Payroll Time — Odoo 19 CE

Enterprise payroll-time evidence and mechanic-productivity analysis for FleetOne addon #28.

This addon implements the FleetWise Version 6 Payroll Time and Time Tracker business intent in Odoo 19 CE while keeping ownership boundaries explicit. It records payroll hours by period, regular/overtime hours, estimated operational payroll cost, approved non-repair employee time, and a reproducible comparison against canonical Repair Order labor. It does **not** create payslips, payroll accounting, salary rules, or journal entries.

## Primary workflow

`Draft → Validated → Closed`

Draft periods accept controlled manual/imported payroll lines. Validation is Manager-only and blocks while Time Tracker rows in the period are still Draft/Confirmed. Validation refreshes productivity snapshots and locks normal entry edits. Closing requires an explicit sign-off note, refreshes evidence one last time, and freezes the period and productivity snapshots.

## FleetWise productivity interpretation

- Payroll Time = hours paid/recorded for the employee/mechanic.
- Repair Hours = canonical employee labor from `fleetone.repair.labor`.
- Non-Repair Hours = approved `fleetone.driver.time` such as training, vacation, sick, administration, or other non-RO time.
- Productivity % = Repair Hours / Payroll Hours × 100.
- Coverage % = (Repair Hours + approved Non-Repair Hours) / Payroll Hours × 100.
- Workshop, Trip, and Assignment durations are reconciliation context only; they are not double-counted into Repair Hours.

## Owner-safe integration

The addon consumes predecessor-owned Driver, Repair, Workshop, Assignment, Trip, Tracker, Unit, and Training contracts. It preserves the active `fleetone.tracker.unit._prepare_payroll_time_bridge_payload()` hook and reclaims the previously deferred `fleetone.driver.time` contract. No executable dependency or reference to addon #29 or later is permitted.

## Runtime boundary

Source-static validation and predecessor-contract validation are included, but only a real Odoo 19 database can prove install/upgrade/runtime success. See `docs/FLEETONE_PAYROLL_TIME_RUNTIME_TESTING.md`.
