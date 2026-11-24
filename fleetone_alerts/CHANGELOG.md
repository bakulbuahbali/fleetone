# Changelog

## 19.0.2.0.1 — 2026-10-12 — Runtime Cleanliness R1

release validation metadata; release version; unique field labels; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.2.0.0

- Rebuilt `fleetone_alerts` #35 from the latest supplied active FleetOne composite.
- Excluded every basename beginning with a digit as user-declared backup.
- Preserved both Tracker alert bridge contracts exactly and retained the historical ACL XML ID.
- Replaced the tutorial scaffold with enterprise Alert Rule, Event, Channel, Subscription,
  Delivery Evidence, Rule Execution and Digest models.
- Added explicit source adapters across completed FleetOne predecessors without moving ownership,
  including the #34 Compliance downstream contract for formal Certificate expiry.
- Added Open → Acknowledged → Resolved/Dismissed workflow, deduplication, cooldown,
  subscription filtering, in-app/activity/email delivery evidence and auto-resolution.
- Added governed hourly evaluation and daily digest-preparation schedulers.
- Added advanced Odoo 19 Search/List/Form/Kanban/Calendar/Pivot/Graph UX where justified,
  statusbar, action buttons, smart buttons, body buttons and One2many row actions.
- Added predecessor smart navigation, including Compliance Certificate Alerts; Settings, QWeb
  Alert Brief/Digest reports, multi-company security and backend anti-bypass guards.
- Hardened manual source evaluation, Rule/Event/recipient company integrity, Delivery/Execution/
  Digest company evidence, and Tracker alert-bridge opt-out authorization.
- Hardened Tracker stale-history detection so open histories use live elapsed time even while the
  predecessor's stored closed-duration field remains zero.
- Replaced any legacy `_sql_constraints` pattern with `models.Constraint` and added Python
  shared-scope uniqueness checks where PostgreSQL NULL semantics require them.
- Added Enterprise Development Guardrail Hard Gates 0–15, preservation/UI/security/parity/
  completeness documentation, deterministic validators and prepared runtime tests.
