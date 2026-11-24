# FleetOne Component — Runtime Repair 2026-08-14

## Trigger

Real Odoo 19 Windows module loading failed on:

`views/component_registry_views.xml`

with:

`Invalid view fleetone.component.registry.search definition`

## Root cause

The search view still used legacy attributes on `<group>` nodes, notably:

`<group expand="0" string="Group By">`

and additional search views used:

`<group name="groupby">`

For the Odoo 19 search-view architecture used by the target environment, these presentation attributes are not valid on search-view groups.

## Bounded correction

All search-view group containers in `fleetone_component` were normalized to plain:

`<group>`

The contained filter definitions and their `context="{'group_by': ...}"` expressions were preserved exactly.

No model ownership, lifecycle behavior, security rule, ACL, field, method, workflow, or dependency was removed or redesigned.

## Validation boundary

This package is source/static repaired. The original reported Windows runtime failure is considered **root-cause corrected in source**, but final runtime PASS still requires the user to install/upgrade this repaired package successfully in Odoo 19.




