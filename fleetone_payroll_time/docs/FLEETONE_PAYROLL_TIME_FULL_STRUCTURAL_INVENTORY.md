# FleetOne Payroll Time — Full Structural Inventory

## Original active source disposition

The current active #28 source (excluding every basename beginning with digit `0`) was a generated Odoo tutorial scaffold with a base-only manifest, commented controller/model/templates/demo, tutorial ACL, a meaningful `docs/folder_file_structure.md`, and one active extension: `fleetone.tracker.unit._prepare_payroll_time_bridge_payload()`.

Meaningful original business intent is preserved: payroll period + detail lines, regular/OT hours and cost, mechanic productivity versus RO/WO time, employee and Unit navigation, import, closing/locking, productivity report, security roles, sequence, lifecycle, reason codes, analytics, and testing. Public tutorial endpoints and fake tutorial model identities are rejected because they had no active business implementation.

## Corrected owned persistent models

1. `fleetone.payroll.period` — lifecycle/sign-off owner for payroll-time periods.
2. `fleetone.payroll.time.line` — entered payroll regular/OT evidence and optional operational provenance.
3. `fleetone.driver.time` — FleetWise-style non-repair Time Tracker reclaimed from Driver #7 handoff.
4. `fleetone.payroll.reason` — manager-maintained non-repair reason codes.
5. `fleetone.payroll.productivity` — workflow-controlled mechanic productivity snapshot.
6. `fleetone.payroll.event` — immutable Payroll Time audit event.

## Transient models

7. `fleetone.payroll.import.wizard` — CSV/XLSX Draft-period import.
8. `fleetone.payroll.close.wizard` — mandatory closing sign-off.
9. `fleetone.payroll.productivity.wizard` — scoped productivity analysis/report launcher.

## Predecessor extensions

- `fleetone.driver`, `hr.employee`, `fleet.vehicle` — Payroll/Time/Productivity smart navigation.
- `fleetone.repair.order` — Payroll context smart navigation.
- `fleetone.workshop.time.entry` — payroll-context navigation only; canonical approved Workshop time remains Repair Labor evidence.
- `fleetone.assignment` — payroll-context navigation.
- `fleetone.trip` — payroll-context navigation.
- `fleetone.tracker.unit` — exact active payroll bridge preserved plus payroll context.
- `fleetone.driver.training` — completes the #8 dynamic Time Tracker handoff using #28 owner-controlled mutation.

## Automation, reporting, validation

- Three sequences: Payroll Period, Payroll Time Line, Time Tracker.
- Shared seed reasons: SICK, VACATION, TRAINING, ADMIN, OTHER.
- Daily bounded follow-up for ended periods still Validated.
- Two QWeb PDF reports: Payroll Time Register and Mechanic Productivity.
- Deterministic source validator, predecessor-contract validator, negative guardrail suite, and Odoo runtime tests.

