# AlertOne 19.0.1.0.5 — Popup Wizard Action Fix

## Bug fixed
In 19.0.1.0.4, clicking interactive popup actions such as **Dismiss** or **Snooze** could raise:

`AlertOne. can't access property "map", action.views is undefined`

## Root cause
The popup JavaScript calls `action.doAction()` directly with an `ir.actions.act_window` dictionary returned by Python. The wizard action dictionaries contained `view_mode` but did not include the explicit `views` array expected by this direct client-side action path.

## Corrections
1. Added explicit `views` to dynamic AlertOne window actions.
2. Added frontend `normalizeWindowAction()` fallback so any future raw act_window action lacking `views` is normalized before `doAction()`.
3. Kept all existing lifecycle/security logic unchanged.
4. Added test coverage for popup wizard action `views`.

## Expected result
- Dismiss popup button opens Dismiss Wizard without JavaScript error.
- Snooze popup button opens Snooze Wizard without JavaScript error.
- Confirm Dismiss closes the alert as `dismissed`; it will not be reminded again.
