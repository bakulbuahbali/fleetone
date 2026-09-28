# FleetOne Alerts — Odoo 19 Community

`fleetone_alerts` is addon **#35** in the published FleetOne dependency order. It is the
enterprise reminder/notification owner above completed operational and governance
predecessors. It does not take ownership of PM, License, Driver qualification,
Documents, Tracker, Fuel/Fluid/Meter, Repair, Recall, Tire, Trip, Violation, Contract,
Insurance, or Compliance lifecycles.

## Business scope

The addon provides a governed Alert Center with explicit rule adapters, deduplication,
cooldown/throttling, subscriptions, in-app evidence, Odoo Activities, optional queued
email, acknowledgement/resolution/dismissal workflow, immutable delivery/run evidence,
and auditable digest snapshots. Rules are explicit Python adapters to known predecessor
models; administrators cannot inject arbitrary models, domains, Python expressions, or
`safe_eval` code.

The initial rule catalog covers Tracker History anomalies, Unit License/Permit,
Driver License/Certification, Documents, PM schedules, Ticklers, Fuel/Fluid/Meter
validation, stale/waiting Repair Orders, Recall campaigns, Tire condition, overdue
Trips, Traffic Violations, Contract expiry, Insurance policy/claim attention, and
Compliance Tasks/Findings/Incidents, and formal Compliance Certificate expiry.

## FleetWise direction

FleetWise Version 6 treats reminders as a shared System Control concern and surfaces
PM/Tickler due work plus expiring Unit/Employee licensing. FleetOne #35 modernizes that
intent as one cross-domain alert orchestration layer while retaining each source record
in its named predecessor owner. Owner-local activities are evidence/signals; Alerts adds
enterprise aggregation, delivery governance and lifecycle without rewriting the source.

## Source preservation

The latest supplied active `fleetone_alerts` source was mostly commented tutorial
scaffold. Its two real bridge contracts are preserved exactly:

- `fleetone.tracker.history`: three alert-candidate fields, two computes and
  `_prepare_alert_bridge_payload()` with all 11 original keys;
- `fleetone.tracker.unit._prepare_alerts_bridge_payload()` with all 9 original keys.

Historical ACL XML ID `access_fleetone_alerts_fleetone_alerts` is also preserved and
repointed to the real Alert Event operator access. Tutorial controllers/templates/demo
and the fake tutorial model are rejected because they contain no executable FleetOne
business capability. Every basename beginning with a digit is excluded as backup.

## Enterprise UX

The Alert Event form uses a real Open → Acknowledged → Resolved/Dismissed statusbar,
header actions, source/rule/delivery smart buttons, body print action and read-only
One2many delivery evidence. Rule forms provide Run Now and evidence navigation.
Alert Center adds List, Kanban, Calendar, Pivot and Graph where useful; all seven owned
persistent models have dedicated Search/List/Form views.

## Security and runtime boundary

UI visibility is never authorization. ACLs, company record rules and backend action
guards control lifecycle. Source drill-down is deliberately non-sudo so an Alerts role
does not grant access to another FleetOne domain. Alert Event, Delivery, Execution and
Digest evidence use protected internal creation/update paths. Manual source evaluation is
company-scoped, Rule/Event/recipient relationships are backend-validated, and disabling
the Tracker alert bridge requires Alerts Manager authority.

This package is source/static validated only. Prepared Odoo tests are included but are
not claimed as executed against the user's Windows Odoo service/database. Fresh install,
upgrade, scheduler, mail/activity and role-matrix runtime acceptance remain separate.

