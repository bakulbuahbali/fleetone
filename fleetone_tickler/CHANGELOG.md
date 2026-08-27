# Changelog

## 19.0.2.0.1

- Runtime Repair Cycle 1 after the first Windows Odoo 19 activation attempt failed while validating `fleetone.vehicle.tickler.category.search`.
- Repaired the complete Odoo 19 search-view structure family, not only the first failing file.
- Removed unsupported attributes from all four Tickler `<search>` roots.
- Removed legacy `expand`/`string` attributes from all four search-view `<group>` containers; filter labels and `group_by` contexts are preserved.
- Added `ODOO19_SEARCH_STRUCTURE_GATE` to the deterministic validator.
- Added a regression test covering Category, Template, Unit Tickler and Event History search views.
- Preserved all business models, fields, methods, XML IDs, ACL/rules, FleetWise behavior, dependencies and enterprise UI features.
- Codex was not executed.

## 19.0.2.0.0

- Direct full enterprise rebuild of `fleetone_tickler` for Odoo 19 Community.
- Excluded every basename starting with a digit as user-declared backup content.
- Restored the named-owner Unit Tickler, Category and Template contracts moved from the Vehicle foundation.
- Reused the existing PM Repair Code authority; no duplicate Repair Code engine.
- Added immutable Tickler event evidence, Due/Attention views, pre-trip finding capture, repair handoff package, Unit and Repair Code smart navigation, settings, reports and runtime tests.
- Removed forward Repair/Recall dependencies from the old backup manifest design.
- Added exact 15-hard-gate documentation and deterministic source validation.

