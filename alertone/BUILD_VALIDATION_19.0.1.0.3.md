# AlertOne Build Validation — 19.0.1.0.3

## Purpose

Corrects the popup Settings default bug found at runtime on Odoo 19.0.20251214 and improves the System Test Lab workflow.

## Runtime Bug Fixed

In 19.0.1.0.2 the helper used:

```python
value = ir_config_parameter.get_param(key)
if value is None:
    return default
```

Odoo `get_param()` has a falsy default when a parameter does not exist. Therefore a never-saved `alertone.enable_popup` could be interpreted as disabled even though the AlertOne product default and Settings field were True.

19.0.1.0.3 now passes the intended default explicitly and notification booleans persist explicit `True`/`False` strings.

## Additional UX Fix

`Create Test Alert` now returns to the same System Test Lab record instead of automatically opening the generated Alert. The generated Alert remains accessible using the `Latest Alert` smart button. The intended acceptance flow is now:

`Prepare Test → Create Test Alert → Send Popup Now`

## Static Validation

- Python compile: PASS
- XML parse: PASS
- Manifest referenced files: PASS
- Object button method references: PASS
- Legacy `<tree>` tags: 0
- Legacy `attrs=`: 0
- Legacy search `<group expand=...>`: 0
- Technical addon name remains: `alertone`
- Dependencies remain: `base`, `mail`, `bus`

## Runtime Validation Still Required

This environment cannot execute the user's Windows Odoo 19.0.20251214 registry/database. After replacing the addon source, restart Odoo and Upgrade AlertOne, then run System Test Lab.
