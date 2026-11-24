# AlertOne System Test Lab

AlertOne 19.0.1.0.4 includes a built-in administrator-only System Test Lab.

Menu:

`AlertOne -> Configuration -> System Test Lab`

Purpose: verify the real AlertOne core engine before creating or enabling a bridge such as `alertone_fleetone`, `alertone_onehr`, `alertone_clinicone`, or `alertone_manufactureone`.

## Full Self-Test

Create a Test Lab record, then click **Run Full Self-Test**.

The lab executes:

1. ST01 Master data and cron definitions
2. ST02 Recipient Group setup
3. ST03 Real date-rule engine creates an alert
4. ST04 Recipient snapshot + deduplication
5. ST05 Acknowledge lifecycle
6. ST06 Snooze + real wake-up cron
7. ST07 Reminder cron + notification routing
8. ST08 Escalation cron
9. ST09 Resolve lifecycle
10. ST10 Reopen lifecycle
11. ST11 Source action / normal ACL path
12. ST12 Delivery audit
13. ST13 Real-time Popup / Toast delivery
14. ST14 Optional email queue test
15. ST15 Dismiss lifecycle

A run is **PASS** when there are no FAIL results. Email is SKIPPED by default and only runs when **Include Email Test** is enabled.

## System Message Trial

Edit:

- Test Alert Title
- Test Message
- Recommended Action
- Severity
- Alert Type
- Recipients
- Channels

Then click **Create Test Alert**. Open **Latest Alert** to inspect the exact message in AlertOne, Chatter, History, Activities, Recipient Snapshot, and Notification Deliveries.

## Important

The System Test Lab is not a mock UI. It calls the same AlertOne rule engine, lifecycle methods, recipient expansion, delivery engine, and cron methods used by application bridges.


## Real-Time Popup Test

Use either:

```text
AlertOne -> Configuration -> System Test Lab -> Send Popup Now
```

or run **Full Self-Test** and inspect **ST13**.

Expected browser behavior: an interactive toast appears automatically in the currently logged-in Odoo web client. The Test Lab Medium alert should expose **Open Alert**, **Acknowledge**, **Snooze**, and **Close** for the responsible administrator. A Manager may also see **Dismiss** when allowed. All interactive AlertOne notifications are sticky and stay visible until the user acts or explicitly closes them. The test uses the official Odoo bus plus AlertOne's backend notification service, which renders through Odoo's standard notification component.
