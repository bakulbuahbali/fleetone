



# FleetOne Trip — Runtime Acceptance

The package is source/static validated only. On the user's Odoo 19 Windows
runtime: replace the complete addon folder, restart Odoo, update Apps List if
needed, install `fleetone_trip`, and require clean registry/schema/security/data/
view/report load.

Smoke the full operator flow: Plan Trip from route and active Assignment line;
verify Unit/Driver matching; create/post passing Pre-Trip inspection; start with
meter readings; Arrive/Depart/Skip stops; Load/Deliver manifest; add and manager-
approve/reject expenses; inspect Tracker snapshot; complete with meters and
optional Post-Trip inspection; verify KPI and both PDF reports. Exercise a failed
inspection and verify Tickler creation fails without Tickler User and succeeds
with that owner role. Verify Trip Event immutability and company boundaries.

Then run one upgrade/idempotency cycle. On failure, repair only the earliest
proven Trip-owned root-cause family and rerun the same gate. Do not patch a
predecessor or Odoo core without direct evidence.




