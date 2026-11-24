# AlertOne 19.0.1.0.3 Fix

## Fixed

1. Popup default configuration bug: a never-saved `alertone.enable_popup` parameter was incorrectly treated as disabled.
2. Notification booleans now persist explicit `True`/`False` values, so defaults work and administrators can still disable them intentionally.
3. `Create Test Alert` now stays on System Test Lab; use `Latest Alert` to open the generated alert.

## Immediate acceptance flow

`System Test Lab → Prepare Test → Create Test Alert → Send Popup Now`
