# FleetOne Maintenance History — Odoo 19 Search View Runtime Repair

## Trigger

A real Windows Odoo 19.0.20251214 activation attempt failed while loading
`views/maintenance_history_views.xml` with:

`Invalid view fleetone.maintenance.history.search definition`

## Proven root cause

The search view used a legacy Group By presentation wrapper:

`<group expand="0" string="Group By">`

The same failure family is already proven in the supplied FleetOne Component and
Vendor runtime-repair evidence. In the target Odoo 19 search-view grammar, those
presentation attributes are not valid on search-view `<group>` containers.

## Bounded correction

The wrapper is now:

`<group>`

All child Group By filters and their `context={'group_by': ...}` expressions are
preserved exactly. No model, field, action, workflow, security rule, ACL, report,
or business capability was removed.

Every search view in this addon was scanned. No search-view `<group>` retains the
legacy `expand`, `string`, or `name` attributes. `scripts/validate_manifest.py`
now enforces this as a source hard gate.

## Validation boundary

This is a source/static root-cause correction based on actual runtime evidence.
Successful Odoo activation must still be proven by the next Windows runtime retest.

