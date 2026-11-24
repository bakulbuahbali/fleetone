# AlertOne 19.0.1.0.6 — Interactive Popup Persistence Fix

## Problem
In 19.0.1.0.5, Info/Low/Medium interactive popups used `sticky=False`. Odoo therefore auto-closed them after the notification timeout even though the popup contained action buttons.

## Correction
- All AlertOne interactive popups now use `sticky=True` for every severity and event.
- Backend `_popup_notification_profile()` always returns sticky=True.
- Frontend `alertone_popup_service.js` also enforces `sticky: true` as a defensive guard.
- Popup remains visible until the user chooses Open Alert, Acknowledge, Snooze, Dismiss, Close, or manually closes the notification.
- Added regression test covering Info, Low, Medium, High, Critical and create/reminder/escalate/resolve/reopen events.

## Runtime acceptance
1. Upgrade AlertOne to 19.0.1.0.6.
2. Hard refresh browser (`Ctrl+F5`) because the backend asset changed.
3. System Test Lab → Prepare Test → Create Test Alert.
4. Do not click anything for at least 30 seconds. The popup must remain visible.
5. Repeat with Send Popup Now. The popup must remain visible.
6. Click Close: only popup closes; alert remains open.
7. Click Acknowledge/Snooze/Dismiss and verify the normal lifecycle behavior.
