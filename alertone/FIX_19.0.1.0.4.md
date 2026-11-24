# AlertOne 19.0.1.0.4 — Interactive Popup Actions

## Added

1. Interactive real-time popup event `alertone_popup`.
2. Odoo backend service with buttons: Open Alert, Acknowledge, Snooze, Dismiss (Manager when allowed), Close.
3. Severity-aware and responsibility-aware button policy.
4. Snooze and Dismiss reuse the existing AlertOne wizards.
5. Popup actions invoke existing guarded server lifecycle methods through the standard Odoo ORM service.
6. AlertOne popup SCSS allows the action buttons to wrap cleanly.

## Hardened

- Dismiss rejects closed alerts server-side.
- Resolved/closed popups do not expose lifecycle-changing actions.
- Info/Low popups remain lightweight.
- Critical remains non-snoozable when the severity master disallows snooze.

## Acceptance flow

`System Test Lab → Prepare Test → Create Test Alert → Send Popup Now`

Then verify the popup buttons and test Acknowledge/Snooze from the popup.
