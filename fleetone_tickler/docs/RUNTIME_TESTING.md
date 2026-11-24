
# FleetOne Tickler — Runtime Testing

## Current runtime truth

- User Windows Odoo version: 19.0.20251214
- Install/Activate attempt #1: **FAIL**
- Proven failure class: Odoo 19 search-view architecture validation
- First failing view: `fleetone.vehicle.tickler.category.search`
- Runtime Repair Cycle 1 source: **READY FOR RETRY**
- Post-repair Windows activation: **NOT YET EXECUTED**
- Odoo test suite after repair: **NOT EXECUTED**

## Repair Cycle 1

The failure family existed in all four Tickler search views. Odoo 19 search roots and search `group` containers are now attribute-free while the actual fields, filters and `group_by` contexts remain unchanged. Static validation includes a dedicated regression gate and runtime test.

## Required retry

Replace the complete addon folder with version `19.0.2.0.1`, restart Odoo, update Apps List and Activate FleetOne Tickler again. Require a clean registry load with no traceback/ERROR/CRITICAL. After install succeeds, run the module `post_install` tests with a positive count and zero failures/errors, verify Tickler roles/UI, and perform upgrade plus repeated-upgrade/idempotency checks.

A new traceback, if any, must drive one bounded root-cause repair class. Features, security and named-owner contracts may not be deleted simply to make installation pass.


