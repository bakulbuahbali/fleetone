
# FleetOne Tickler — Full Structural Inventory

## Active original addon baseline

After excluding basenames beginning with a digit, the current original addon contains **12 active files**. Its active Python is an Odoo tutorial scaffold with **0 executable Tickler business ORM models**; the active historical ACL ID is `access_fleetone_tickler_fleetone_tickler`. The design document describes a richer intended Tickler system, but it is not executable source.

A stronger preserved business contract exists in the completed Vehicle foundation's original-contract registry, which explicitly moved these models to this named owner:

- `fleetone.vehicle.tickler` — 26 fields and 17 methods;
- `fleetone.vehicle.tickler.category`;
- `fleetone.vehicle.tickler.template`.

## Corrected source identities

Persistent/transient/extension identities: **11**.

- Persistent: `fleetone.vehicle.tickler`, `.category`, `.template`, `fleetone.tickler.event`.
- Extensions: `fleet.vehicle`, `fleetone.pm.repair.code`, `res.config.settings`.
- Transients: `fleetone.tickler.close.wizard`, `fleetone.tickler.pretrip.wizard`, `fleetone.tickler.repair.package.wizard`, `.line`.

Static inventory after final build: **79 field declarations**, **113 method declarations**, **1 Odoo 19 `models.Constraint`**, **61 XML IDs**, **14 ACL rows**, **4 record rules**, **38 Odoo test methods**.

UI inventory: **7 list**, **7 form**, **4 search**, **1 kanban**, **1 calendar**, **1 pivot**, **1 graph**, **1 real statusbar**, **8 smart buttons**, and **29 object buttons**.

## Preservation result

- Original main Tickler fields: **26/26 preserved**.
- Original main Tickler methods: **17/17 preserved**.
- Historical active ACL XML ID: **preserved and repointed to the canonical real Tickler model**.
- Legacy `_sql_constraints`: **0 remaining**.
- Digit-prefix backup artifacts in final package: **0**.



