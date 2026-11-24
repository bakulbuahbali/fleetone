



# FleetOne Vehicle — Odoo 19 Community

`fleetone_vehicle` is addon #5 in the FleetOne standalone development order. It completes the **vehicle-owned Unit Master layer** on top of the canonical Odoo model `fleet.vehicle`; it does not create a second operational vehicle master.

## Authoritative baseline

- Active original FleetOne sources from the 14 Aug 2026 full FleetOne export.
- Every file whose **basename begins with a digit** is treated as user backup/history and excluded from the corrected addon.
- Functional blueprint: FleetWise Documentation Version 6, especially Unit Forms pages 41–54 and Change Unit ID page 48.
- Predecessors: `fleetone_base`, `fleetone_security`, `fleetone_vendor`, and `fleetone_cost`.
- Architecture: standalone FleetOne. Core247 is not a dependency and is not referenced.

## Vehicle-owned capabilities

FleetOne Base already supplies the broad FleetWise Unit fields (Unit ID, class/status, department/location, PM-group reference, dimensions, fuel/meter baselines, highway tax, acquisition/disposal, warranty/insurance summary, UDFs, and notes). Vehicle adds:

- FleetWise-style Unit Type (vehicle / equipment / fixed asset);
- controlled vehicle lifecycle with real business action buttons;
- physical Condition Code master;
- equipment serial number and tire configuration details;
- owner/operator/lessor/insurer relationships through `res.partner`, including reverse partner smart-button navigation;
- acquisition vendor integration through `fleetone.vendor`;
- controlled, audited **Change Unit ID** workflow preserving database identity;
- Unit-ID-only FleetOne creation semantics: a neutral native Odoo Fleet model is supplied automatically when no make/model is chosen, because Odoo requires `fleet.vehicle.model_id`;
- Unit picture gallery with professional list/form/search coverage;
- Unit smart buttons for pictures, attached files, Cost Analytics, and Security Audit;
- backend manager authorization for Base-owned, Vehicle-owned, and key native Odoo Unit Master fields once a FleetOne Unit ID is assigned;
- destructive deletion blocked for managed Units, with controlled retire/sold lifecycle and manager-only archival after terminal lifecycle;
- Odoo 19 source hardening and enterprise validation/tests.

## Deliberate ownership boundaries

The original addon mixed many later-domain engines into `fleetone_vehicle`. Those are not silently deleted. They are explicitly registered for later owners in `docs/FLEETONE_VEHICLE_MASTER_MODEL_REGISTRY.md`: component -> `fleetone_component`, license -> `fleetone_license`, meter -> `fleetone_meter`, PM -> `fleetone_pm`, tickler -> `fleetone_tickler`, tracker -> `fleetone_tracker`, contract -> `fleetone_contract`, tool assignment -> `fleetone_tool`, maintenance integration -> repair/workshop/history owners, and stock transfer behavior -> inventory/transfer owners.

This matches the FleetWise separation: Unit Master and Change Unit ID are distinct from Unit Component, Unit License & Permit, Unit Meter, PM Schedule and Tickler forms.

## Source validation

From the addon root, run:

```bash
python3 scripts/validate_manifest.py
```

The packaged source passes this deterministic gate and Python compileall.

## Runtime status

Source/static validation is included and has been executed for this generated package. Windows Odoo fresh install/upgrade/runtime tests have **not** been executed by ChatGPT. Install/upgrade acceptance therefore remains a separate gate.







## Digital Inspections 19.0.3.0.0

This full addon is included in the seven-addon Digital Inspections batch. Read README_UPGRADE_ID.md, MANUAL_DIGITAL_INSPECTIONS_ID.md and UAT_DIGITAL_INSPECTIONS_ID.md in the package root. AlertOne integration is deferred. Runtime acceptance on the target Odoo 19 database is required.
