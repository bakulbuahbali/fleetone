# FleetOne PM — Enterprise Development Guardrail

This document is a **hard gate**, not advisory prose. A repair may not weaken an earlier gate merely to make installation or tests pass.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

- PROJECT: FleetOne standalone.
- ADDON: `fleetone_pm`, addon #20.
- TARGET: Odoo 19 Community.
- AUTHORITATIVE ACTIVE BASELINE: the latest user-supplied complete FleetOne export, excluding every file whose **basename begins with digit `0`**.
- FUNCTIONAL BLUEPRINT: FleetWise Documentation Version 6, especially PM Group pages 26–28, Unit PM Schedule page 52, Due PM page 65, Create/Update PM Schedule page 116, plus Meter-replacement continuity.
- PRESERVATION RULE: no active business contract is discarded without KEEP / KEEP_AND_HARDEN / MERGE_WITHOUT_LOSS / MOVE_TO_NAMED_OWNER / DEFER_WITH_CONTRACT / REJECT_WITH_REASON evidence.
- ALLOWED CHANGE: full rewrite inside `fleetone_pm`, Odoo 19 adaptation, security hardening, UI completion, predecessor integration.
- FORBIDDEN CHANGE: Core247 dependency, later-addon executable reference, second Unit/Meter/Fuel/Component/Cost/Repair engine, deletion of valid business intent, fake runtime claims.
- VERIFIED SOURCE STATUS: deterministic source validation only; Windows Odoo runtime not executed here.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

ChatGPT owns architecture, model ownership, feature depth, preservation, UI/UX, dependency direction and acceptance criteria. Codex may only implement a narrowly defined defect from authoritative runtime evidence. Codex may not redesign, simplify, delete, merge away, or relocate FleetOne PM capability on its own.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

The active source inventory and predecessor relocation contracts must be reconciled before removing anything. The active Tracker bridge method is preserved. The legacy ACL XML ID is preserved and hardened. The Vehicle-era Unit PM Schedule is recreated here because predecessor ownership registries explicitly moved it to addon #20.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

A green test does not authorize an incomplete PM product. Enterprise completion requires PM master/template, Unit schedule, due logic, completion history, Meter/Fuel continuity, security, search/list/form UX, navigation, configuration, reports, downstream contracts, documentation and tests.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

`docs/FLEETONE_PM_FULL_STRUCTURAL_INVENTORY.md` must account for every active original file/model/method/ACL intent and every final production model/extension. Digit-prefixed backups are evidence only and are excluded from the package.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

One business concern per Python file. Business names use FleetWise/FleetOne terminology. Lifecycle, compute, validation and navigation sections are separated. No giant generic `models.py` implementation.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Transactional forms require logical headers, statusbar where a lifecycle exists, smart navigation, grouped business controls, evidence/history tabs, clear read-only identity, and body actions only when they perform real business work.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

`docs/FLEETONE_PM_UI_UX_MATRIX.md` is mandatory. Every persistent PM model/extension has an explicit decision for List/Search/Form/Kanban/Pivot/Graph/buttons/navigation instead of accidental UI coverage.

## HARD GATE 8 — SEARCH VIEW WAJIB

Every independently browsed PM model has an explicit Search view with business fields, filters and useful Group By controls. Unit PM Schedule and PM Completion are independently searchable.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Lists expose operational identity, status, due evidence, ownership and relevant interval/history information. Lists may not be generic `name/value` scaffold grids.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

Buttons and readonly expressions are never the authorization boundary. Python methods, ACLs, record rules, immutable evidence and capability tokens must independently reject unauthorized operations. Cross-company access is fail-closed.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

Use direct names, short helpers, explicit domains, small comments, no metaprogramming for ordinary business logic, no raw SQL for lifecycle work, and no hidden side effects whose purpose cannot be understood by a human maintainer.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain ownership, invariants, why a predecessor authority is reused, or why an unusual security/continuity decision exists. Tutorial comments and comments that merely repeat code are not acceptable.

## HARD GATE 14 — CODEX RETRY LIMIT

Codex is a bounded implementation worker. A Codex repair requires a concrete Odoo traceback/test failure and a frozen allowed-change scope. Maximum **three** evidence-driven repair cycles are allowed for one runtime gate. If the third bounded repair does not close the proven defect, execution returns to ChatGPT for root-cause/architecture review. Nested Codex, speculative retry, broad rewrite and infinite retry are forbidden.

Codex was **not executed** for this Direct Full Addon Build.

For the current Windows install gate, three evidence-driven repair cycles have now been consumed by concrete Odoo tracebacks. Version `19.0.2.0.3` is therefore the final source retry in this sequence. A further failure must return to architecture/root-cause review; a fourth incremental repair cycle is forbidden.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

`docs/FLEETONE_PM_ENTERPRISE_COMPLETENESS_MATRIX.md` is mandatory and distinguishes source completeness from runtime proof. After runtime evidence exists, a repaired source may be `SOURCE_READY_FOR_WINDOWS_INSTALL_RETRY: YES` while `WINDOWS_ODOO_INSTALL_VALIDATED` remains NO until the repaired package is actually retested.

> The numbering intentionally follows the user's gate list. **Hard Gate 11 is not invented.**

## Codex execution boundary — canonical wording

Codex is **not architect, not simplifier, and not an autonomous retry engine**. It is a **bounded implementation worker** only. Architecture, feature ownership, preservation decisions, dependency direction, enterprise UX and acceptance criteria remain frozen by ChatGPT before any Codex repair is allowed.


## Runtime repair cycle 1 — 2026-08-20

The supplied Windows Odoo traceback is accepted as runtime evidence. Scope is frozen to the Odoo 19 relational-field domain/view-validation defect family. The repair may remove invalid UI-domain dependencies, add regression gates, and preserve backend company rules/constraints; it may not redesign PM, delete enterprise features, change model ownership, or invoke Codex as architect. This consumes repair cycle 1 under Hard Gate 14.

