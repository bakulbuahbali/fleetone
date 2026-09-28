# FleetOne Workshop — Runtime Testing

Current package status is source/static only. Do not convert deterministic validation into an install/upgrade claim.

Recommended user-side Odoo 19 flow after full-folder replacement:

1. Restart the intended Odoo 19 Windows service/server.
2. Update Apps List.
3. Activate `FleetOne Workshop Management`.
4. Verify menus/security and create a disposable Inside Repair Order → Send to Workshop flow.
5. Exercise Site/Bay/Team planning, assignment, technician time submission/approval, Part Request approval/stock handoff, QA and Workshop completion.
6. Run Repair Close workflow separately and verify Workshop never closes Repair evidence by bypass.
7. Run module tagged tests in an isolated disposable database before calling runtime/frozen status.

Truth markers:

- `CODEX_EXECUTED: NO`
- `WINDOWS_ODOO_INSTALL_VALIDATED: NO`
- `ODOO_TESTS_EXECUTED: NO`
- `BROWSER_UI_VALIDATED: NO`

## Runtime Repair Cycle 1

Observed Windows activation failure on `19.0.2.0.0`:

- failing file: `data/workshop_qa_data.xml`
- failing model: `fleetone.workshop.qa.item`
- failing method: `create()`
- failing gate: `require_workshop_manager(self.env)`
- repair: shared Workshop role helper now honors server-side `env.su` while
  retaining explicit group checks for ordinary environments
- retry package: `19.0.2.0.1`

The next Windows activation attempt must prove that all five default QA items
load successfully and that installation proceeds beyond this data file.


## Runtime Repair Cycle 2

Observed Windows activation failure after Cycle 1 (`19.0.2.0.1`):

- failing file: `views/workshop_order_views.xml`
- failing view: `fleetone.workshop.order.search`
- failing filter: `Overdue`
- runtime message: `Unsearchable field “overdue”`
- root cause: `overdue` is non-stored computed and had no `search=` translator
- repair: keep live compute semantics, add `_search_overdue()` over stored
  `promised_date` and `state`, plus load `overdue` explicitly for list decoration
- retry package: `19.0.2.0.2`

The next Windows activation attempt must prove the Workshop Order search view loads and
installation continues beyond this point. Under Hard Gate 14, one bounded runtime repair
cycle remains if a new, distinct defect is proven.

