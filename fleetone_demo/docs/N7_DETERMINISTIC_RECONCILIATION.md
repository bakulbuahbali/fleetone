

# PHASE N7 — Deterministic Reconciliation

## Scope
N7 reconciles the legacy FleetOne Demo navigation into the canonical whole-stack FleetOne navigation contract.

The whole-stack menu blueprint is authoritative for UX structure, while ownership remains distributed across the 40 FleetOne addons. `fleetone_base` owns the canonical domain roots, including `Administration & Integration`. `fleetone_demo` owns only the Demo control-plane subtree.

## Canonical contract
- Canonical parent: `fleetone_base.menu_fleetone_domain_admin`
- Canonical Demo XMLID: `fleetone_demo.menu_fleetone_demo`
- Canonical action: `fleetone_demo.action_demo_datasets`
- No independent permanent Demo application root.

## Legacy upgrade closure
Odoo module upgrades do not automatically remove old `ir.ui.menu` records merely because source XML no longer declares them. N7 therefore retires the exact v38 recovery XMLIDs:

- `fleetone_demo.menu_fleet_demo_entry`
- `fleetone_demo.menu_fleet_demo_datasets`

The reconciliation uses stable XMLIDs only. It does not search by menu name, sequence, or mutable production sequence.

## Non-goals
N7 does not create fake menus/actions for Integration, Security, Mobile, Reporting, Dashboard, or other FleetOne domains. Those capabilities remain owned by their respective addons.

## Runtime status
Static/package gates are prepared by this build. Native Windows Odoo install/upgrade remains a runtime acceptance step and is not claimed by source-only validation.


