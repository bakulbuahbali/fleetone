# FleetOne PM — Direct Full Addon Build Report

## Project Identity Preflight

- Project: **FleetOne standalone**
- Addon: **`fleetone_pm` (#20)**
- Target: **Odoo 19 Community Edition**
- Implementation baseline: latest user-supplied complete FleetOne export, with every file whose basename starts with digit `0` excluded from the implementation baseline
- Functional blueprint: **FleetWise Documentation Version 6**
- Direct predecessors consumed only where executable contracts require them; no Core247 dependency and no FleetOne #21+ executable reference
- Implementation mode: **Direct Full Addon Build**
- Codex executed: **NO**

## Original active-source inventory

The supplied `fleetone_pm` export contains 15 file blocks. Two are digit-prefixed backups (`00__manifest__.py` and `models/00__init__.py`) and are excluded, leaving 13 active files. Most active files are generic/commented Odoo scaffold. The meaningful active executable contract is the inherited `fleetone.tracker.unit._prepare_pm_bridge_payload()` method with its exact eight-key payload. The active manifest/documentation also preserves the business intent for PM Group/Template, Unit PM Schedule, Due PM, reminder, and future Repair/WO bridge. The legacy ACL external ID `access_fleetone_pm_fleetone_pm` is preserved but repointed to the real Unit PM Schedule model and hardened to the PM role hierarchy.

The Vehicle predecessor ownership registry had already moved `fleetone.vehicle.pm.schedule` and the Create/Update PM utility to addon #20. The corrected addon therefore recreates that PM-owned capability here without creating a second Unit, Meter, Fuel, Component, Cost, Repair, Workshop, or history engine.

## Enterprise architecture delivered

Base `fleetone.pm.group` stays the PM Group authority and is extended with unlimited `fleetone.pm.group.line` templates. `fleetone.pm.repair.code` provides PM task identity. `fleetone.vehicle.pm.schedule` owns per-Unit PM schedules with EACH/AT, FLOATING/REGULAR, Service Level, Days/Miles/Hours/Fuel/Other intervals, due evaluation, identity protection, Last Service baselines, completion workflow, service-package payload, and future-owner completion capability. `fleetone.pm.completion` is immutable evidence with a distinct `baseline` versus normal `completion` evidence type.

Meter calculations reuse predecessor lifetime/effective values, preserving PM continuity after physical meter replacement. Fuel intervals read posted predecessor Fuel evidence only. Create/Update PM Schedule is implemented as controlled template synchronization, including narrowly scoped system-owned auto-generation that does not require a Unit creator to receive PM privileges and does not assign the superuser as PM Owner.

Professional Odoo UX includes explicit PM Repair Code, Group Schedule, Unit Schedule, Due PM and History navigation; Search/List/Form/Kanban/Pivot/Graph coverage; statusbar; smart buttons; body actions; One2many row actions; historical-baseline, completion, schedule-sync and service-package wizards; Unit/Tracker/Meter Replacement integrations; configuration; PM Schedule Card and Due PM QWeb reports.

## Guardrail and Codex boundary

All user-defined hard gates are represented using the user's exact numbering, intentionally without Hard Gate 11. Codex is **not architect, not simplifier, and not an autonomous retry engine**. It is a **bounded implementation worker** only. No Codex process was used to create this addon. If later runtime evidence exposes a defect, Codex may repair only a frozen, evidence-backed scope, with a maximum of three evidence-driven repair cycles for one runtime gate before architecture/root-cause review returns to ChatGPT.

## Source validation boundary

Deterministic source validation and independent static review passed. The canonical validator reports 25 Python files AST/compile-clean, 17 XML files parseable, 17 model/extension identities, 167 field declarations, 174 method declarations, 2 Odoo 19 `models.Constraint` declarations, zero active legacy `_sql_constraints`, 58 XML IDs, 23 ACL rows, 5 company record rules, 53 prepared Odoo test methods, and complete enterprise view/action/security gates.

Three Windows activation attempts were executed by the user and each progressed farther through Odoo 19 view loading. Attempt 1 exposed an invalid `company_ids` relational-domain dependency; attempt 2 exposed an invalid PM History `default_period`; attempt 3 exposed a forbidden inherited-view selector based on the translatable `string` label in Meter Replacement. Repair cycle 3 removes that selector family by anchoring on the technical field `carry_pm_schedules_requested` and audits all inherited PM views. The repaired package has not yet been re-run on Windows; therefore no runtime PASS or production-ready claim is made.

## Runtime repair cycle 1

Evidence: Odoo 19.0.20251214 rejected `views/pm_group_line_views.xml` because the `pm_group_id` relational-field domain referenced `company_ids`, which is not a field on `fleetone.pm.group.line`. The repair removes company-context dependencies from rendered relational selector domains, while existing multi-company record rules and backend constraints remain unchanged and authoritative. A regression test and static domain-context gate were added.

Codex was not executed for this repair.

## Runtime repair cycle 2

Evidence: after replacing with 19.0.2.0.1, Odoo 19.0.20251214 progressed past the first failing view and rejected `views/pm_completion_views.xml` because `default_period="this_month"` is not a valid Odoo 19 time-filter period ID. The repair uses `default_period="month"`, preserves the filter name and user-facing label, audits the complete PM XML set for the same family, and adds both a runtime regression test and `ODOO19_DATE_FILTER_DEFAULT_PERIOD_GATE`.

Codex was not executed for this repair.

## Runtime repair cycle 3

Evidence: after replacing with `19.0.2.0.2`, Odoo 19.0.20251214 progressed past both earlier defects and rejected `views/meter_replacement_views.xml` because view inheritance may not use attribute `string` as a selector. The failing XPath was `//group[@string='Preservation Options']`. The repair anchors on the stable technical field contained in that same predecessor group: `//group[field[@name='carry_pm_schedules_requested']]`.

All seven inherited PM views and every inheritance XPath were audited. No `@string` selector remains. A runtime regression test and `ODOO19_INHERIT_SELECTOR_STABILITY_GATE` were added.

Codex was not executed for this repair. This is repair cycle 3, the final bounded cycle allowed by Hard Gate 14 for this install gate. If the final retry still fails, a fourth incremental repair is forbidden; architecture/root-cause review must occur first.

## Canonical status

```text
PROJECT_IDENTITY_PREFLIGHT: PASS
HARD_GATE_0: PASS
HARD_GATE_1: PASS
HARD_GATE_2: PASS
HARD_GATE_3: PASS
HARD_GATE_4: PASS
HARD_GATE_5: PASS
HARD_GATE_6: PASS
HARD_GATE_7: PASS
HARD_GATE_8: PASS
HARD_GATE_9: PASS
HARD_GATE_10: PASS
HARD_GATE_12: PASS
HARD_GATE_13: PASS
HARD_GATE_14: PASS
HARD_GATE_15: PASS
ORIGINAL_ACTIVE_FEATURE_LOSS: NONE
LEGACY_SQL_CONSTRAINTS_REMAINING: 0
CORE247_DEPENDENCY: FORBIDDEN
LATER_ADDON_DEPENDENCY_GATE: PASS
CODEX_EXECUTED: NO
USER_WINDOWS_INSTALL_ATTEMPT_1: FAIL
USER_WINDOWS_INSTALL_ATTEMPT_2: FAIL
USER_WINDOWS_INSTALL_ATTEMPT_3: FAIL
REPAIR_CYCLE_1_SOURCE_STATUS: SUPERSEDED_BY_ATTEMPT_2
REPAIR_CYCLE_2_SOURCE_STATUS: SUPERSEDED_BY_ATTEMPT_3
REPAIR_CYCLE_3_SOURCE_STATUS: READY_FOR_FINAL_RETRY
CODEX_RETRY_BUDGET: EXHAUSTED_AFTER_CYCLE_3
WINDOWS_ODOO_INSTALL_VALIDATED: NO
ODOO_TESTS_EXECUTED: NO
SOURCE_STATIC_VALIDATION: PASS
SOURCE_READY_FOR_WINDOWS_INSTALL_RETRY: YES
```

