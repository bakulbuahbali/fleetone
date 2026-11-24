# AlertOne — Enterprise Alert & Notification Management System for Odoo 19 CE

Technical addon: `alertone`

Target: Odoo 19 Community Edition.

Addon version: `19.0.1.0.4`.

## Core capabilities

- Central Alert Center and KPI Dashboard
- Alert lifecycle: New, Active, Acknowledged, Snoozed, Escalated, Resolved, Dismissed, Expired, Cancelled
- Severity: Info, Low, Medium, High, Critical
- Alert Types
- Generic Alert Rules
- Date/Datetime rule engine with H-x trigger stages
- Safe literal Odoo domains (no arbitrary Python entered from the UI)
- Rule evaluation batching and idempotent deduplication
- Assignment to User or AlertOne Team
- Assignment strategies: Fixed User, Fixed Team, Source Record User, Source Record Manager, Bridge Hook
- Recipient Groups using `res.partner`
- Recipient snapshot and deduplication
- In-App / Alert Center, **Popup / Toast (Real-Time)**, Odoo Activity, Chatter, Email channels
- Notification Delivery audit records
- Snooze wizard and automatic wake-up
- Reminders
- Manual and automatic escalation
- Resolve / Dismiss / Reopen
- Alert history / audit trail
- Multi-company security
- Bridge-ready APIs
- Built-in administrator-only System Test Lab with PASS/FAIL results
- Demo data and automated tests

## Dependencies

```python
['base', 'mail', 'bus', 'web']
```

`bus` is declared explicitly because Popup / Toast uses Odoo real-time bus delivery. `web` is declared explicitly because AlertOne 19.0.1.0.4 adds a backend notification service that renders interactive buttons through Odoo's standard web notification/action/ORM services.

## Installation

Copy the `alertone` folder into a configured custom addons path, restart Odoo, update Apps List, then install **AlertOne**.

CLI example:

```bash
python odoo-bin -d <database> -i alertone --stop-after-init
```

Upgrade:

```bash
python odoo-bin -d <database> -u alertone --stop-after-init
```

Use the command format/path appropriate to the Windows Odoo installation being used.


## Built-in System Test Lab

Menu:

```text
AlertOne -> Configuration -> System Test Lab
```

The Test Lab uses the real AlertOne core engine and is intended as the acceptance gate before a business bridge is enabled. **Run Full Self-Test** exercises master data, date-rule evaluation, Recipient Group expansion/deduplication, recipient snapshot, acknowledge, snooze, isolated wake-up logic used by cron, reminder processing, escalation, resolve, reopen, source ACL path, delivery audit, **real-time Popup / Toast dispatch**, and dismiss.

Email testing is intentionally OFF by default. Enable **Include Email Test** only when you want the self-test to queue a real Odoo email to the current test Contact.

The **System Message Trial** tab lets an administrator edit the alert title, message, recommended action, severity, recipients, and channels, then create a real test alert without installing any FleetOne/OneHR/ClinicOne/ManufactureOne bridge.

See `SYSTEM_TEST_GUIDE.md` for the 15 test cases, including real-time Popup / Toast delivery.

## Security roles

- AlertOne User
- AlertOne Supervisor
- AlertOne Manager
- AlertOne Administrator

Odoo Settings/System Administrators imply AlertOne Administrator.

Manual alert creation requires AlertOne Supervisor or higher. AlertOne Users work through guarded actions such as Acknowledge and Snooze instead of direct record editing.

## Assignment vs Recipient

```text
Assignment      = who is responsible for handling the alert.
Recipient Group = who must be informed about the alert.
```

Recipient Groups use `res.partner`. Alert records store a `recipient_partner_ids` snapshot for auditability. Assigned users/teams remain a separate responsibility concept and are not silently inserted into the Recipient Group snapshot; they see the alert through assignment/team access rules.

## Bridge API

### Create from trusted bridge Python code

Bridge addons execute server-side Python and should use the private bridge hook after
performing their own business/security checks. The leading underscore intentionally
keeps the hook outside normal RPC exposure:

```python
alert = self.env['alertone.alert']._create_from_source(
    rule_code='FLEET_CONTRACT_EXPIRY',
    record=contract,
    stage_code='H7',
)
```

Optional approved overrides can be supplied, for example:

```python
alert = self.env['alertone.alert']._create_from_source(
    rule_code='FLEET_BREAKDOWN',
    record=vehicle,
    severity_id=self.env.ref('alertone.severity_critical').id,
    due_datetime=fields.Datetime.now(),
    alert_message='Vehicle breakdown reported.',
)
```

### Resolve from trusted bridge Python code

```python
self.env['alertone.alert']._resolve_from_source(
    rule_code='FLEET_CONTRACT_EXPIRY',
    record=contract,
    note='Contract renewed.',
)
```

Public helpers `create_from_source()` / `resolve_from_source()` remain available for
privileged server-side use, but require AlertOne Supervisor access and preserve source
record access checks. Do not use context flags as a security bypass.

### Direct lifecycle API

```python
alert.acknowledge_alert()
alert.snooze_alert(snooze_until, reason='Waiting for vendor')
alert.resolve_alert(note='Completed', resolution_code='DONE')
alert.dismiss_alert('Not applicable')
alert.escalate_alert(escalation_rule, reason='Manual escalation')
alert.reopen_alert()
```

## Date rule trigger stages

`offset_value` is interpreted as:

```text
30 = 30 days/hours BEFORE due
7  = 7 days/hours BEFORE due
0  = at due
-1 = 1 day/hour AFTER due
```

A date rule selects the latest trigger stage reached. When a newer stage creates a new open alert, older open stage alerts for the same rule/source are cancelled as superseded.

## Cron jobs

- Evaluate Alert Rules — every 15 minutes
- Wake Snoozed Alerts — every 15 minutes
- Process Reminders — every 15 minutes
- Process Escalations — every 15 minutes
- Expire Alerts — hourly
- Cleanup / Archive Closed Alerts — daily

Automatic cleanup is disabled by default (`retention_months = 0`).

## Notification behavior

- **In-App**: the alert is visible persistently in AlertOne to internal users who are recipients and have the required AlertOne access group.
- **Popup / Toast (Real-Time)**: sends an automatic Odoo web-client popup through the official Odoo 19 `bus`. AlertOne's backend web service renders guarded action buttons using the standard Odoo notification/action/ORM services. The user does not need to open AlertOne. All interactive AlertOne popups are sticky and stay visible until the user acts or explicitly closes them. The recipient must be an active internal Odoo user and the Odoo browser/session must be connected. Buttons are role/severity-aware: Open Alert, Acknowledge, Snooze, Dismiss (Manager only when allowed), and Close.
- **Odoo Activity**: creates/updates `mail.activity` only for internal users; snooze closes the active follow-up activity and wake-up can schedule it again. Resolve notifications never create a new follow-up activity.
- **Email**: queues email only when the contact has an email address and email is enabled. AlertOne records the delivery as `Queued`; final SMTP delivery remains the responsibility of Odoo's mail queue/server.
- **Chatter**: posts on the AlertOne record and attempts to post on the source record when it supports Chatter and access permits it.
- **Webhook**: reserved for a future addon; core V1 intentionally does not call external endpoints.

External contacts do not gain Odoo ACL or source-record access merely because they receive an email notification.

## Rule engine safety

The UI does not accept arbitrary Python code for conditions. `domain_expression` is parsed with `ast.literal_eval`. Complex business conditions, custom assignment, and auto-resolution belong in bridge Python code.

## Important integration principle

The core addon contains no FleetOne, OneHR, ClinicOne, ManufactureOne, EAM, or other domain-specific model dependency.

Recommended integrations:

```text
alertone_fleetone
alertone_onehr
alertone_clinicone
alertone_manufactureone
alertone_eam
```

## Tests

Included tests cover lifecycle, bridge deduplication, Recipient Group expansion/deduplication, recipient snapshot behavior, cron processing, and guarded security actions.



## Version 19.0.1.0.4 — Interactive Popup Actions

- Popup bus event is now `alertone_popup`.
- Adds a backend AlertOne web service using Odoo's standard notification, action, and ORM services.
- Popup buttons are security-aware and never bypass server checks.
- Default action policy:
  - Info / Low: Open Alert + Close.
  - Medium: Open Alert + Acknowledge + Snooze + Close.
  - High: same as Medium, sticky.
  - Critical: Open Alert + Acknowledge + Close, sticky (Snooze hidden when severity disallows it).
  - Dismiss is added only for AlertOne Managers when the rule allows dismiss.
- Snooze and Dismiss open the existing AlertOne wizards; no duplicate lifecycle logic was introduced.
- Closed/Resolved popups do not expose lifecycle-changing buttons.
- Dismiss server actions now reject already-closed alerts.

See `INTERACTIVE_POPUP_GUIDE.md`.

## Version 19.0.1.0.3 — Popup Settings Reliability Fix

- Fixed missing `alertone.enable_popup` being interpreted as disabled.
- Notification boolean settings now persist explicit `True` / `False`.
- `Create Test Alert` stays in System Test Lab so `Send Popup Now` remains visible.
- Real-time Popup / Toast from 19.0.1.0.2 remains based on official Odoo `bus` `simple_notification`.

## Version 19.0.1.0.2 — Real-Time Popup

This version adds the `popup` notification channel and uses the official Odoo 19 CE bus `simple_notification` service. No custom replacement notification framework is introduced. See `POPUP_NOTIFICATION_GUIDE.md`.


## 19.0.1.0.6
- Interactive popup persistence fix: all AlertOne action popups are sticky and remain visible until the user explicitly acts or closes them.
