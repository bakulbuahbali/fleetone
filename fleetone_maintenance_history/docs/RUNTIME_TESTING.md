# Runtime Testing Gate

Run only after all predecessor addons through `fleetone_workshop` are installed and healthy in the target Odoo 19 database.

Minimum runtime acceptance:

1. fresh install `fleetone_maintenance_history` on a disposable database containing predecessors;
2. registry load without warnings/errors from this addon;
3. create/open a Repair Order and confirm a history row appears;
4. add/edit/remove Job, Labor, and Part lines and confirm snapshot refresh;
5. create/update Workshop Order and confirm Workshop summary refresh;
6. close then reopen a Repair Order and confirm statusbar/date/cost evidence updates;
7. verify Viewer cannot create/write/unlink history rows through RPC/UI;
8. verify allowed-company isolation;
9. verify Unit / Repair / Workshop smart buttons;
10. verify Quick Review filters for Repair Code, Assembly, Cost Code;
11. verify Saved Filters are user-scoped;
12. render Summary and Detail PDF reports;
13. run reconciliation cron manually;
14. upgrade the addon on a disposable copy of the actual database;
15. only then perform the actual database upgrade.

Do not label runtime PASS from static parsing alone.


## PostgreSQL identifier gate

Every `fields.Many2many` declaration must either generate a relation-table name
within PostgreSQL's 63-byte identifier limit or declare a stable explicit short
`relation` name. The Bulk Print Unit selector intentionally uses
`fo_mh_bulk_vehicle_rel`. Any future long model/comodel pairing must be rejected
by `scripts/validate_manifest.py` before Odoo activation.

