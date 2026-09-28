# Full Structural Inventory

## Original active scaffold baseline

The uploaded active `fleetone_maintenance_history` source (excluding basenames beginning with `0`) consisted of the generated addon scaffold: root metadata/init, commented controller examples, empty/commented demo, a folder-structure design note, commented placeholder model, an ACL CSV aimed at the placeholder model, and commented placeholder views/templates. The active manifest only depended on `base` and loaded the placeholder views plus demo. No active business model implementation or active business XML record was present.

The corrected addon preserves the meaningful identity/summary, keeps compatibility placeholder filenames where useful, and replaces non-functional scaffold content with the enterprise implementation.

## Corrected model registry

### Owned persistent models

1. `fleetone.maintenance.history` - one protected read-model header per Repair Order.
2. `fleetone.maintenance.history.job` - Repair Code/Assembly/Cost snapshot.
3. `fleetone.maintenance.history.labor` - mechanic/employee/vendor labor snapshot.
4. `fleetone.maintenance.history.part` - Part Usage snapshot.
5. `fleetone.maintenance.history.saved.filter` - user-owned reusable review criteria.

### Owned transient models

6. `fleetone.maintenance.history.filter.wizard` - FleetWise-style quick Unit/code review.
7. `fleetone.maintenance.history.bulk.print.wizard` - multi-unit/date report selection.

### Extensions

- `fleetone.repair.order` - synchronization + Maintenance History smart button/action.
- `fleetone.repair.job` - source detail sync hook.
- `fleetone.repair.labor` - source detail sync hook.
- `fleetone.repair.part` - source detail sync hook.
- `fleetone.workshop.order` - Workshop snapshot sync + History smart button.
- `fleetone.workshop.assignment` - execution-metric synchronization bridge.
- `fleetone.workshop.time.entry` - approved-hours synchronization bridge.
- `fleetone.workshop.qa.check` - QA-result synchronization bridge.
- `fleetone.department`, `fleetone.location`, `fleetone.cost.code`, `fleetone.pm.repair.code` - protected-snapshot bridge for authorized Replace & Delete master-code workflows.
- `fleet.vehicle` - History smart button + lifetime maintenance cost/count.
- `res.config.settings` - review defaults + controlled reconcile action.

## Security inventory

- privilege: FleetOne Maintenance History
- groups: Viewer, Analyst, Auditor, Manager, Administrator
- persistent snapshots: read-only ACLs
- saved filters: Analyst CRUD with own-user/company rules
- wizards: Analyst transient CRUD
- record rules: allowed-company scope on header/detail; own-user saved-filter scope; manager allowed-company saved-filter scope
- method-level mutation guard on history header/detail

## UI inventory

- main header: list, kanban, form, search, pivot, graph
- Repair Code detail: list, form, search
- Labor/Vendor detail: list, form, search
- Part Usage detail: list, form, search
- Saved Filter: list, form, search
- Quick Review wizard
- Bulk Print wizard
- inherited Unit, Repair Order, Workshop Order, Settings forms
- Repair > Maintenance History menu hierarchy

## Report inventory

- Maintenance History Summary QWeb PDF
- Maintenance History Detail QWeb PDF
- multi-record bulk print wizard

## Automation inventory

- post-install backfill in bounded 250-record batches for pre-existing Repair Orders
- six-hour bounded reconciliation cron for missing and recently changed Repair/Workshop evidence
- synchronous source hooks on Repair header, Job, Labor, Part, Workshop Order, Assignment, Time Entry, and QA changes

