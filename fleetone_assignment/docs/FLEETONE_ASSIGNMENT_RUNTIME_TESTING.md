
# FleetOne Assignment — Runtime Acceptance

This package is source/static validated only. Real acceptance must use the
user's Odoo 19 Windows environment; no runtime PASS is claimed by this package.

## Required acceptance sequence

Replace the complete addon folder, restart Odoo, update Apps List if needed,
then install/activate `fleetone_assignment`. Require a clean registry, schema,
security/data and view load. Execute the prepared `fleetone_assignment` tagged
tests and require all 32 discovered methods to execute without ERROR/FAIL.

Then perform an operator smoke covering: Draft creation; approval; start; Unit
current Driver; open canonical `fleetone.driver.assignment`; Hold/Resume;
reassignment; close/handover; both QWeb reports; immutable history; company
scope; and role boundaries. Specifically verify Driver #7 compatibility by
selecting Driver A from Unit Master, switching to Driver B, then clearing the
Driver and confirming one coherent period chain. Reopen/Close a bridge period
and confirm Unit current Driver stays synchronized.

For anti-bypass acceptance, while an Assignment is Active/On Hold verify that
direct Unit current-Driver clear, direct period Close, period archive and period
Reopen are rejected. Perform the same lifecycle through Reassign/Close and
confirm it succeeds and records stop meter/location evidence.

Finally perform at least one upgrade/idempotency run after a successful fresh
install. If a traceback occurs, fix only the earliest proven Assignment-owned
root-cause family, retain all previous hardening, and rerun the same failed
stage. Do not patch predecessors or Odoo core without direct evidence.


## Runtime repair cycle 1 — 2026-08-21

Windows Odoo 19.0.20251214 reached `views/assignment_views.xml` and rejected
the inline Unit / Driver Periods list because it used child field `status`. The
canonical child model `fleetone.driver.assignment` exposes `state`. Version
19.0.2.0.2 corrects the view to `state` and adds a deterministic inline
relational field-contract validator. Re-run activation from the beginning; do
not alter predecessor addons or the database for this rolled-back install
attempt.

