
# FleetOne Assignment — Direct Full Corrected Build Report

## Identity

- Project: FleetOne standalone
- Addon: `fleetone_assignment` (#26)
- Target: Odoo 19 Community
- Version: `19.0.2.0.2`
- Authoritative baseline: latest supplied FleetOne composite, excluding every basename beginning with digit `0`
- Functional blueprint: FleetWise Documentation Version 6
- Direct Full Addon Build: YES
- Codex executed by ChatGPT for this build: NO

## Architecture / ownership result

`fleet.vehicle` remains the sole Unit master and `fleetone.driver` remains the
Driver identity. Assignment #26 owns the controlled operational assignment
engine and **reclaims the exact `fleetone.driver.assignment` contract explicitly
deferred by Driver #7**. It does not introduce a parallel Unit, Driver, HR,
Tracker, License, Tool, Trip, Payroll, or accounting master.

The original active Assignment source was mostly scaffold/design material. Its
working Tracker bridge, historical ACL XML ID, and valid enterprise intent are
preserved. License/Certification and Tracker signals are consumed from their
predecessor owners. Tool Assignment is not pulled backward because Tool
Inventory/Tool are #30/#31; Trip and Payroll remain #27/#28 downstream owners.

## Final predecessor inverse review

The packaging gate found that an earlier candidate implemented the period model
but did not yet preserve the full Driver #7 handoff. That candidate was **not**
released. Version 19.0.2.0.1 corrects the issue before packaging:

- Driver handoff fields preserved: **15/15**;
- Driver handoff methods preserved: **9/9**;
- predecessor `state = active/closed` semantics retained; no parallel `status`
  replacement field;
- direct Driver selection/switch/clear reconciled to the same period rows;
- manual bridge Close/Reopen stays synchronized with Unit current Driver;
- live controlled Assignment periods cannot be closed, archived, reopened, or
  bypassed by clearing Unit current Driver directly;
- Assignment provenance and meter/location handover evidence are additive.

This is the Hard Gate 2 no-loss correction that was intentionally required
before issuing the full addon.

## Windows runtime repair cycle 1

The user executed a real install/activation attempt on Windows Odoo
19.0.20251214. Registry/schema/security/data loading progressed to
`views/assignment_views.xml`, where Odoo rejected the main Assignment form
because the inline `driver_assignment_ids` child list referenced field
`status`. The child comodel is `fleetone.driver.assignment`; its preserved
Driver #7 public workflow field is `state` (`active` / `closed`) and the source
intentionally forbids a parallel replacement `status` field.

Bounded correction: the inline column is changed from `status` to `state`. No
Python business model, predecessor addon, security contract, workflow, or
dependency direction is altered. The full Assignment XML set is scanned for
the same inline relational child-field mismatch family, and the deterministic
validator now resolves owned inline One2many/Many2many child comodels and rejects
unknown child fields before Odoo view compilation.

This repair is source/static validated only. The corrected package has not yet
been re-run on Windows, so runtime PASS is not claimed. Codex was not executed.

## Enterprise implementation

- Draft → Approved → Active ↔ On Hold → Done / Cancelled backend workflow;
- Manager approval/back-to-draft/reassign/close and User start/hold/resume/quick-assign actions;
- Unit/Driver planning and effective periods with overlap/collision prevention;
- operational Driver and License/Certification readiness checks;
- immutable Assignment History and canonical Unit–Driver period evidence;
- SLA deadline, overdue activity review, operational amount reference without accounting/payroll posting;
- Search/List/Form/Kanban/Calendar/Pivot/Graph UI where appropriate;
- real statusbar, smart buttons, body actions and One2many row actions;
- QWeb Assignment Order and terminal Handover reports;
- company-aware Viewer/User/Auditor/Manager/Administrator security plus backend method guards;
- Odoo 19 / PostgreSQL hardening for view grammar, ORM inheritance, `models.Constraint`, dependency direction, duplicate XML IDs, and identifier length;
- 32 prepared post-install test methods; test quantity is not treated as enterprise completeness by itself.

## Hard Gate source status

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
HARD_GATE_11: PASS
HARD_GATE_12: PASS
HARD_GATE_13: PASS
HARD_GATE_14: PASS
HARD_GATE_15: PASS

DRIVER_HANDOFF_FIELDS_PRESERVED: 15/15
DRIVER_HANDOFF_METHODS_PRESERVED: 9/9
DRIVER_CURRENT_CLEAR_LIFECYCLE_RECONCILED: YES
CONTROLLED_ASSIGNMENT_BYPASS_BLOCKED: YES
TEST_METHOD_COUNT: 32
ORIGINAL_ACTIVE_FEATURE_LOSS: NONE
LEGACY_SQL_CONSTRAINTS_REMAINING: 0
LATER_ADDON_DEPENDENCIES: 0
CORE247_DEPENDENCY: 0
CODEX_EXECUTED: NO
RUNTIME_EXECUTED: YES
USER_WINDOWS_INSTALL_ATTEMPT_1: FAIL
RUNTIME_FAILURE_STAGE: XML_VIEW_VALIDATION
RUNTIME_FAILURE_ROOT_CAUSE: INLINE_CHILD_FIELD_STATUS_MISMATCH
REPAIR_CYCLE_1_SOURCE_STATUS: READY_FOR_RETRY
WINDOWS_ODOO_INSTALL_VALIDATED: NO
SOURCE_READY_FOR_ODOO_RUNTIME_TEST: YES
MOVE_READY: NOT_YET_CLAIMED

