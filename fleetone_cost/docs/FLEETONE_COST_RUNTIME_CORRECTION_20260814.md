# FleetOne Cost — Runtime Correction 2026-08-14

## Proven failure

`TypeError: __bases__ assignment: 'FleetVehicleLogContract' object layout differs from 'FleetVehicleLogContract'`

The failure occurred during Odoo registry model-class setup.

## Exact root cause

The active `models/vehicle_cost.py` used a plain Python helper as a direct base
together with `models.Model` for both native Fleet ORM extensions.

## Correction

Both ORM classes now inherit only `models.Model`. Security logic remains under
the same FleetOne model method names and delegates to module-level authorization
helpers. This is a targeted Odoo 19 compatibility repair, not a redesign.

RUNTIME_RETRY: PENDING

## Runtime attempt 2 — invalid window-action target

Windows Odoo advanced past the earlier ORM class-layout failure and then stopped
while loading `views/res_config_settings_views.xml` with:

`ValueError: Wrong value for ir.actions.act_window.target: 'inline'`

The settings action now uses `target="current"`, which is a valid Odoo 19 window
action target. The source validator now rejects any future invalid target value.

RUNTIME_ATTEMPT_2: FAIL
TARGETED_SOURCE_CORRECTION_2: PASS
WINDOWS_RUNTIME_RETRY_2: PENDING

