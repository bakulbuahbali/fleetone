# AlertOne Build Validation — 19.0.1.0.4

## Purpose

Adds interactive action buttons to the real-time Popup / Toast channel while preserving the AlertOne 19.0.1.0.3 lifecycle, security, recipient, reminder, escalation, and Settings fixes.

## Odoo 19 CE Reference Used

The supplied official Odoo 19 CE source confirms:

- `bus.bus._sendone()` can dispatch a typed real-time event to the logged-in user's partner bus channel.
- Odoo's notification component supports `buttons` with `name`, optional `icon`, optional `primary`, and an `onClick` callback.
- Odoo's notification service supports `title`, `type`, `sticky`, `buttons`, and auto-close behavior.
- The standard frontend ORM service exposes `orm.call(model, method, args, kwargs)` for public model methods.
- Odoo actions returned as dictionaries can be executed by the action service.

AlertOne 19.0.1.0.4 therefore uses a custom bus event `alertone_popup` and a small backend web service that renders through Odoo's standard notification component.

## Interactive Popup Actions

Default policy:

```text
Info / Low
→ Open Alert
→ Close

Medium
→ Open Alert
→ Acknowledge
→ Snooze
→ Close

High
→ Open Alert
→ Acknowledge
→ Snooze
→ Close
→ Sticky

Critical
→ Open Alert
→ Acknowledge
→ Close
→ Sticky

Manager, when rule permits
→ Dismiss is additionally available
```

`Snooze` opens the existing Snooze wizard. `Dismiss` opens the existing Dismiss wizard. `Acknowledge` invokes the existing guarded lifecycle method. `Close` affects only the browser popup.

## Security

Button visibility is advisory only. Server-side AlertOne methods still enforce:

- AlertOne role;
- responsibility/team scope;
- current lifecycle state;
- rule allow/deny policy;
- severity snooze policy;
- company record rules.

Dismiss was additionally hardened so a closed alert cannot be dismissed through RPC.

## Static Validation

- Python files parsed/compiled: PASS
- XML files parsed: PASS
- JavaScript syntax (`node --check`): PASS
- Manifest data/demo references: PASS
- Manifest backend asset references: PASS
- Local XML references: PASS, excluding Odoo-generated `model_*` external IDs
- Object button method references: PASS
- `alertone_popup` backend event: PASS
- `alertone_popup` frontend subscription: PASS
- Open Alert button: PASS
- Acknowledge button: PASS
- Snooze button: PASS
- Dismiss button: PASS
- Close button: PASS
- Server capability policy: PASS
- Closed-alert Dismiss guard: PASS
- Legacy `<tree>` tags: 0
- Legacy `attrs=`: 0
- Legacy `states=`: 0
- Legacy search `<group expand=...>`: 0

## Runtime Acceptance Required

This build environment cannot run the user's Windows Odoo 19.0.20251214 registry/database/browser. After source replacement:

```text
Restart Odoo
→ Apps
→ AlertOne
→ Upgrade
→ refresh/hard-refresh browser once because a new backend JS asset was added
→ System Test Lab
→ Prepare Test
→ Create Test Alert
→ Send Popup Now
```

Expected for the default Medium Test Lab alert assigned to the current AlertOne Administrator:

```text
Open Alert
Acknowledge
Snooze
Dismiss
Close
```

Dismiss is expected because AlertOne Administrator implies Manager. For a normal responsible AlertOne User, Dismiss must not appear.
