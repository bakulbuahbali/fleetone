
# Changelog

## 19.0.2.0.3 — 2026-10-12 — Runtime Cleanliness R1

compute storage separation; release validation metadata; release version; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.2.0.2

- Runtime repair cycle 1 for Windows Odoo 19.0.20251214 activation.
- Fixed the inline Unit / Driver Periods One2many inside the Assignment form: the child model `fleetone.driver.assignment` publishes `state`, not `status`.
- Preserved the Driver #7 public `state` contract (`active` / `closed`) and did **not** add a parallel compatibility `status` field.
- Scanned all Assignment inline relational subviews for the same parent/child model-context field mismatch family.
- Hardened `scripts/validate_manifest.py` with an inline relational subview field-contract gate so this defect family is rejected before Odoo view compilation.
- No predecessor addon, workflow, ACL, record rule, model ownership, or later-addon dependency was changed.

## 19.0.2.0.1

- Completed the final predecessor inverse review before packaging.
- Preserved the **entire Driver #7 `fleetone.driver.assignment` handoff** instead
  of replacing it with a parallel status contract: all 15 published fields and
  all 9 published methods remain available, including computed `is_current`,
  computed `state` (`active` / `closed`), meter snapshots, overlap validation,
  `action_close`, `action_reopen`, and the predecessor create/write hooks.
- Added Assignment provenance to the same canonical period rows without
  renaming or duplicating the predecessor model.
- Finished Driver #7's deferred current-Driver lifecycle: direct Driver switch
  closes the prior bridge period, direct Driver clear closes its open bridge
  period, manual bridge Close clears the canonical Unit current Driver, and
  Reopen restores it without creating a duplicate open period.
- Added fail-closed anti-bypass guards so a Unit controlled by an Active/On Hold
  Assignment cannot have its Driver cleared, its controlled period closed,
  archived, or reopened independently of the Assignment Reassign/Close flow.
- Added a dedicated short `fleetone.driver.assignment` sequence and start/stop
  odometer/hour-meter evidence.
- Removed the dead/commented tutorial controller package; no public HTTP route is shipped.
- Expanded prepared runtime acceptance coverage to 32 test methods and made the
  static guardrail require at least 30 meaningful tests plus the critical
  predecessor-handoff/anti-bypass cases.
- Retained all 19.0.2.0.0 features and hardening.

## 19.0.2.0.0

- Rebuilt addon #26 from the current active FleetOne Assignment source.
- Excluded every basename beginning with a digit as user-declared backup.
- Replaced the nonfunctional scaffold with the documented enterprise Assignment
  domain while preserving the active tracker bridge and legacy ACL XML ID.
- Implemented canonical Unit–Driver assignment header, lines, stages, types,
  policies, selection rules, immutable event history and compatibility
  `fleetone.driver.assignment` periods.
- Reconciled the Driver #7 downstream handoff for
  `fleetone.driver.assignment`.
- Added backend-protected workflow, overlap checks, Driver eligibility and
  License/Certification compliance policy checks.
- Added professional List/Form/Search/Kanban/Calendar/Pivot/Graph views,
  statusbar, action buttons, smart buttons, body buttons and One2many row
  actions.
- Added Unit/Driver/Employee/Partner/Tracker inherited navigation.
- Added SLA review cron/activity and QWeb Assignment/Handover report.
- Added Hard Gate 0–15 documentation, static validator and Odoo runtime test
  source.

