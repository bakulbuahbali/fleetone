
# Changelog

## 19.0.2.0.4 — 2026-10-12 — Runtime Cleanliness R1

deprecated domain API; release validation metadata; release version; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.2.0.3

- Closed the complete Tickler safe-delete owner path exposed by FleetOne Demo Reset: the Tickler parent already owns deletion of its baseline Event through a private internal capability, but Odoo ACL still denied the Event `unlink`.
- Added a **narrow Manager read+unlink ACL bridge** for `fleetone.tickler.event`. Direct Event deletion remains forbidden because `FleetOneTicklerEvent.unlink()` still requires the process-local internal capability.
- Preserved the parent lifecycle gate: only Draft/Cancelled Ticklers with no lifecycle history beyond the baseline Event can be deleted.
- Added runtime regression coverage for safe parent deletion, Manager Event ACL availability, and direct Manager Event deletion denial.
- Added deterministic static gates and negative mutation coverage for the complete ACL/capability pairing.
- No Tickler generator, sequence, lifecycle, record rule, model ownership, forward dependency, or UI behavior was broadened.

## 19.0.2.0.2

- Fixed Tickler Responsible role validation to honor Odoo implied group hierarchy through `res.users.has_group()`.
- A Tickler Manager/User that implies Tickler Viewer is now valid as Responsible; direct-only `group_ids` membership is no longer required.
- Added deterministic source gate and regression coverage for implied Viewer membership.
- No Tickler lifecycle, ACL, record-rule, dependency, model ownership, or UI contract changed.

## 19.0.2.0.1

- Runtime Repair Cycle 1 after the first Windows Odoo 19 activation attempt failed while validating `fleetone.vehicle.tickler.category.search`.
- Repaired the complete Odoo 19 search-view structure family, not only the first failing file.
- Removed unsupported attributes from all four Tickler `<search>` roots.
- Removed legacy `expand`/`string` attributes from all four search-view `<group>` containers; filter labels and `group_by` contexts are preserved.
- Added `ODOO19_SEARCH_STRUCTURE_GATE` to the deterministic validator.
- Added a regression test covering Category, Template, Unit Tickler and Event History search views.
- Preserved all business models, fields, methods, XML IDs, ACL/rules, FleetWise behavior, dependencies and enterprise UI features.
- Codex was not executed.

## 19.0.2.0.0

- Direct full enterprise rebuild of `fleetone_tickler` for Odoo 19 Community.
- Excluded every basename starting with a digit as user-declared backup content.
- Restored the named-owner Unit Tickler, Category and Template contracts moved from the Vehicle foundation.
- Reused the existing PM Repair Code authority; no duplicate Repair Code engine.
- Added immutable Tickler event evidence, Due/Attention views, pre-trip finding capture, repair handoff package, Unit and Repair Code smart navigation, settings, reports and runtime tests.
- Removed forward Repair/Recall dependencies from the old backup manifest design.
- Added exact 15-hard-gate documentation and deterministic source validation.



