# FleetOne PM — Runtime Testing

## Current evidence

`USER_WINDOWS_INSTALL_ATTEMPT_1: FAIL`

Attempt 1 on Odoo 19.0.20251214 at `localhost:8070` stopped while validating `views/pm_group_line_views.xml`: a rendered relational selector depended on `company_ids`, which is not a field on `fleetone.pm.group.line`. Version `19.0.2.0.1` repaired that relational-domain/view-validation family.

`USER_WINDOWS_INSTALL_ATTEMPT_2: FAIL`

After full replacement with `19.0.2.0.1`, Odoo progressed farther and stopped while validating `views/pm_completion_views.xml`: `Invalid default period this_month for date filter`. Version `19.0.2.0.2` changed only the invalid internal period ID to `month` and added a whole-addon date-filter gate.

`USER_WINDOWS_INSTALL_ATTEMPT_3: FAIL`

After full replacement with `19.0.2.0.2`, Odoo progressed farther and stopped while validating `views/meter_replacement_views.xml`: `View inheritance may not use attribute 'string' as a selector.` The failing inheritance spec was `//group[@string='Preservation Options']`.

## Root-cause repair cycle 3

Cycle 3 is deliberately bounded to the Odoo 19 inherited-view-selector family:

- `views/meter_replacement_views.xml`: replace the translatable label selector with `//group[field[@name='carry_pm_schedules_requested']]`.
- The PM Continuity group, PM Schedules smart button, `Check PM Continuity` action, security groups, predecessor model, and Meter continuity behavior are unchanged.
- The predecessor Meter form really contains the technical field `carry_pm_schedules_requested` inside the Preservation Options group, so the new anchor targets the same semantic location without relying on translated presentation text.
- Audited all seven inherited PM views and all inheritance XPath expressions. No `@string` selector remains.
- Added a post-install regression test and deterministic `ODOO19_INHERIT_SELECTOR_STABILITY_GATE`.
- No model ownership, security rule, ACL, workflow, FleetWise capability, or predecessor contract was weakened.

Canonical repair status:

`REPAIR_CYCLE_1_SOURCE_STATUS: SUPERSEDED_BY_ATTEMPT_2`  
`REPAIR_CYCLE_2_SOURCE_STATUS: SUPERSEDED_BY_ATTEMPT_3`  
`REPAIR_CYCLE_3_SOURCE_STATUS: READY_FOR_FINAL_RETRY`  
`CODEX_RETRY_BUDGET: EXHAUSTED_AFTER_CYCLE_3`  
`WINDOWS_ODOO_INSTALL_VALIDATED: NO`  
`ODOO_TESTS_EXECUTED_AFTER_REPAIR: NO`

## Required final retry

1. Replace the entire `fleetone_pm` directory with version `19.0.2.0.3`; do not merge with the old folder.
2. Restart Odoo 19.0.20251214.
3. Update Apps List.
4. Activate `fleetone_pm` again.
5. If this retry succeeds, run the prepared `post_install` test suite and then an upgrade/idempotency gate before freezing the addon.
6. If another traceback appears, **do not start repair cycle 4**. Hard Gate 14 is exhausted for this install gate; perform architecture/root-cause review of the remaining runtime surface first.

A successful activation alone is not a production-ready claim.

