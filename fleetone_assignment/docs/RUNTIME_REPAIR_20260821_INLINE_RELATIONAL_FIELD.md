
# FleetOne Assignment — Runtime Repair 2026-08-21

## Trigger

The first real Windows activation on Odoo 19.0.20251214 failed while validating
`fleetone.assignment.form` in `views/assignment_views.xml`. Odoo reported:

`Field "status" does not exist in model "fleetone.driver.assignment"`.

## Proven root cause

The main Assignment form embeds an inline list for One2many
`driver_assignment_ids`. Once Odoo enters that inline list, the field context is
`fleetone.driver.assignment`, not the parent `fleetone.assignment`. The inline
list used `<field name="status"/>`, but the preserved Driver #7 public contract
contains `state`, computed as `active` / `closed`. The addon intentionally has no
parallel `status` field.

## Bounded correction

Only the invalid child view reference is corrected:

- before: `<field name="status" widget="badge"/>`
- after: `<field name="state" widget="badge"/>`

No business model field is renamed or added. No predecessor source is changed.
Security, workflow, history, current-driver synchronization, reports, and addon
dependency direction remain unchanged.

## Prevention

`scripts/validate_manifest.py` now extracts explicit relational comodels from
owned Python fields and validates fields inside inline One2many/Many2many
subviews against the child model. The complete Assignment XML set checks 3
inline relational containers and 35 child fields. A negative regression copy
that reintroduces `status` is rejected before packaging.

## Runtime boundary

`SOURCE_STATIC_VALIDATION: PASS` after this repair does not mean runtime PASS.
The corrected package must be activated again on the user's Windows Odoo
environment.

