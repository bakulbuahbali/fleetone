# FleetOne Maintenance History - Source Completion Report

## Identity

- Project: FleetOne
- Addon: `fleetone_maintenance_history`
- Sequence: #24 of 40
- Target: Odoo 19 Community
- Corrected version: `19.0.2.0.3`
- Functional blueprint: FleetWise Documentation Version 6
- Predecessor boundary: through `fleetone_workshop` (#23)
- Architecture: standalone FleetOne; no Core247 dependency
- Backup rule: every basename starting with `0` excluded

## Architecture decision

Maintenance History is a protected read model, not a competing Repair Order system. `fleetone_repair` owns transactional maintenance evidence and `fleetone_workshop` owns internal shop execution. The addon synchronizes one history header per Repair Order plus read-only detail snapshots.

## Guardrail status - source/static stage

PROJECT_IDENTITY_PREFLIGHT: PASS
HARD_GATE_0: PASS
HARD_GATE_1: PASS
HARD_GATE_2: PASS
HARD_GATE_3: PASS
HARD_GATE_4: PASS
HARD_GATE_5: PASS
HARD_GATE_6: PASS
HARD_GATE_7: PASS
HARD_GATE_8: PASS
HARD_GATE_9: PASS
HARD_GATE_10: PASS
HARD_GATE_12: PASS
HARD_GATE_13: PASS
HARD_GATE_14: PASS
HARD_GATE_15: PASS
ORIGINAL_ACTIVE_FEATURE_LOSS: NONE IDENTIFIED
LEGACY_SQL_CONSTRAINTS_REMAINING: 0
CORE247_DEPENDENCY: FORBIDDEN
CODEX_ROLE: BOUNDED_IMPLEMENTATION_WORKER ONLY
CODEX_EXECUTED_BY_CHATGPT: NO
RUNTIME_EXECUTED_BY_CHATGPT: NO
WINDOWS_ODOO_INSTALL_VALIDATED: NO
SOURCE_STATIC_VALIDATION: PASS
PYTHON_COMPILEALL: PASS
XML_PARSE: PASS
SOURCE_READY_FOR_WINDOWS_INSTALL_TEST: YES

## First Windows runtime failure and bounded correction

The first real activation attempt on Odoo `19.0.20251214` failed during
`registry._setup_models__()` before XML/data loading with:

`TypeError: __bases__ assignment: 'FleetOneDepartment' object layout differs from 'FleetOneDepartment'`

Root cause was confined to this addon: two bridge files mixed ordinary Python
helper classes directly into Odoo ORM model Python bases. The same pattern was
present in seven extensions, so all seven directly related occurrences were
corrected together. Business behavior was preserved; only the unsafe Python
inheritance mechanism was replaced by module-level helper functions.

This is a source correction based on real runtime evidence. A new Odoo activation
must still prove the next runtime gate.

## Second Windows runtime/validation failure and bounded correction

The next real activation attempt advanced past the prior registry-inheritance
failure and then stopped with Odoo validation:

`Table name 'fleet_vehicle_fleetone_maintenance_history_bulk_print_wizard_rel' is too long`

Root cause: `vehicle_ids` on
`fleetone.maintenance.history.bulk.print.wizard` omitted the Many2many `relation`
argument. Odoo therefore generated a 64-byte relation-table identifier, one byte
over PostgreSQL's 63-byte identifier limit. The field now uses the explicit,
stable relation table `fo_mh_bulk_vehicle_rel` with `wizard_id` and `vehicle_id`
columns. All other Many2many declarations in this addon were checked and were
already explicit/short. Static validation now rejects this failure family before
runtime.

This remains a bounded root-cause repair. Runtime activation must be tried again;
no install/upgrade PASS is claimed by this source package.

## Runtime boundary

This report does not claim fresh-install, upgrade, registry-load, report-render, cron, or live database PASS. Those require the user's real Odoo 19 runtime and database.
## Third Windows runtime failure and bounded correction

The next real activation attempt advanced through model setup, PostgreSQL relation
validation, and into XML data loading, then failed while compiling:

`fleetone.maintenance.history.search`

with:

`Invalid view fleetone.maintenance.history.search definition`

The current source still used the legacy search-view container
`<group expand="0" string="Group By">`. This is the same Odoo 19 failure family
previously proven and repaired in earlier FleetOne addons such as Component and
Vendor. The container is now plain `<group>`; every contained field, filter, domain,
XML ID, and `context={'group_by': ...}` expression is preserved.

All Maintenance History search views were scanned in the same bounded pass. No
other search-view group retains legacy `expand`, `string`, or `name` attributes.
The source validator now rejects this Odoo 19 search-view grammar regression.

Runtime activation after this correction remains pending user retest. No runtime
PASS is claimed.


