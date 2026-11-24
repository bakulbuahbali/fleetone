# AlertOne Interactive Popup / Toast Notification Guide

Addon version: `19.0.1.0.4`

## Purpose

The Popup / Toast channel shows AlertOne messages automatically in the Odoo web client. The user does **not** need to open the AlertOne menu. Version 19.0.1.0.4 adds guarded action buttons directly on the popup.

## Odoo mechanism

Backend flow:

```text
AlertOne notification engine
→ bus.bus._sendone(user.partner_id, "alertone_popup", payload)
→ Odoo bus_service
→ AlertOne backend web service
→ Odoo notification service
```

The notification itself is still rendered by Odoo's standard notification component. AlertOne only adds a small backend service that maps the bus payload to Odoo notification buttons and calls standard ORM/action services.

## Popup buttons

```text
Open Alert
Acknowledge
Snooze
Dismiss (Manager only when allowed)
Close
```

`Close` only closes the browser popup. It does not change the AlertOne record and does not stop future reminders.

`Acknowledge` calls the normal `action_acknowledge()` method.

`Snooze` opens the existing AlertOne Snooze wizard so the user can choose Default Duration, 1 Hour, 4 Hours, Tomorrow, 3 Days, 7 Days, or Custom.

`Dismiss` opens the existing Dismiss wizard and therefore still requires a reason. It is only presented to AlertOne Managers when the alert is open and the rule allows dismiss.

## Default severity policy

```text
Info      → Open Alert + Close; sticky
Low       → Open Alert + Close; sticky
Medium    → Open Alert + Acknowledge + Snooze + Close; sticky
High      → Open Alert + Acknowledge + Snooze + Close; sticky
Critical  → Open Alert + Acknowledge + Close; sticky
Escalated → follows severity buttons; popup is sticky
Resolved  → Open Alert + Close; success style; no lifecycle-changing button
```

If the current user is not responsible for an alert, Acknowledge/Snooze are not shown. A recipient-only user can still receive the message and, when the user has AlertOne access, open the alert.

## Security

Browser button visibility is only a convenience. Every button that changes data calls the existing server method, which re-checks role, responsibility, state, rule policy, and severity policy. Manipulating the browser payload does not bypass AlertOne security.

## Test immediately

```text
Home → AlertOne → Configuration → System Test Lab
→ Prepare Test
→ Create Test Alert
→ Send Popup Now
```

Expected: the popup appears in the logged-in Odoo browser with buttons appropriate to the current Test Lab severity and current user's role/responsibility.

## Browser cache after upgrade

19.0.1.0.4 adds a new backend JavaScript asset. After restarting Odoo and upgrading the addon, refresh the Odoo browser. If an old asset bundle remains visible, use a hard refresh once.

## Limitation

Interactive web popup requires a connected/logged-in Odoo browser session. Persistent Alert Center and Email remain the fallback for users who are offline.
