## Upgrade-safe change in 19.0.2.0.3

The automatic whole-stack runtime reconciler is intentionally not executed during `fleetone_base` upgrade. Navigation ownership is a source-level contract, not a side-effect of upgrading the base addon.

# FleetOne Base — Runtime Navigation Acceptance

## Purpose

`fleetone_base` is the single runtime reconciliation point for the FleetOne Home Menu architecture. A user upgrades `fleetone_base` once; the reconciler scans existing FleetOne menu XMLIDs across installed addons and deterministically reparents them to the nine canonical Home Menu application roots.

## Expected Home Menu result

The Odoo Home Menu / app launcher MUST expose these nine FleetOne business-domain applications directly:

1. FleetOne Master
2. Repair & Maintenance
3. Tire & Fluid
4. Fleet Operations
5. Cost & Expense
6. Compliance & Insurance
7. Tools & Inventory
8. Fleet Analytics
9. Administration & Integration

There MUST NOT be a visible top-level `FleetOne` wrapper application containing the nine domains.

The former `FleetOne`, `Configuration`, and `Master Data` containers are retained only as backward-compatible XMLIDs and are deactivated/detached by the runtime reconciler.

## Runtime procedure

1. Replace the existing `fleetone_base` addon with this package.
2. Restart Odoo if the server keeps Python bytecode loaded.
3. Upgrade **only `fleetone_base`**.
4. Refresh the browser/session.
5. Click the Odoo Home Menu / app launcher (grid icon).
6. Verify the nine FleetOne domain applications are visible directly.
7. Open each domain and verify its existing installed addon menus appear beneath the correct business domain.

## Contract

No individual FleetOne addon upgrade is required solely to move its already-installed menu records. The reconciler uses the XMLID/module ownership already stored in `ir.model.data`.

## Idempotency

Running the reconciliation repeatedly produces the same hierarchy and should result in zero additional menu mutations after the first successful run.
