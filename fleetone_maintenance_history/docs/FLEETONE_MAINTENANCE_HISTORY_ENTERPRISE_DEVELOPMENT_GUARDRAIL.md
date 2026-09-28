# FleetOne Maintenance History - Enterprise Development Guardrail

This document is a **hard gate**, not advisory style guidance. A future Codex run may implement bounded changes only after these gates are kept intact. Codex is never the architect, never authorized to simplify away business capability, and never allowed to retry indefinitely.

## PROJECT IDENTITY PREFLIGHT - HARD GATE 0

Must remain: FleetOne standalone, addon `fleetone_maintenance_history`, Odoo 19 CE, addon #24, FleetWise V6 functional blueprint, dependencies only on earlier addons, basename-prefix-`0` files excluded, Core247 forbidden.

**PASS condition:** identity can be stated exactly before any code edit.

## HARD GATE 1 - CODEX BUKAN ARCHITECT

Architecture is fixed: Repair owns transaction truth; Workshop owns shop execution; Maintenance History owns a protected read model. Codex may implement/fix within this design but may not merge models, replace the read model with an unrelated dashboard, or move ownership.

## HARD GATE 2 - EXISTING FUNCTION PRESERVATION

Do not drop active model, field, method, XML-ID, ACL, report, wizard, menu, or documented compatibility contract without an explicit preservation decision. Basenames beginning with `0` are intentionally excluded backups and do not form the active baseline.

## HARD GATE 3 - ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

A passing unit test is insufficient if users cannot search, navigate, print, audit, or understand the maintenance history. Completeness requires business workflow + security + UI + reporting + integration evidence.

## HARD GATE 4 - FULL STRUCTURAL INVENTORY

Before edits, inventory active files, models, fields, methods, XML IDs, ACLs, record rules, actions, menus, reports, tests, and predecessor contracts. Keep `FLEETONE_MAINTENANCE_HISTORY_FULL_STRUCTURAL_INVENTORY.md` current.

## HARD GATE 5 - HUMAN-FRIENDLY CODING STRUCTURE

Code is separated by responsibility (`maintenance_history.py`, source bridges, vehicle/repair/workshop integrations, settings, wizards). Avoid monolithic generated code and hidden magic. Names must communicate business purpose.

## HARD GATE 6 - PROFESSIONAL FORM DESIGN

The main form must present real business hierarchy: source Repair Order, statusbar, smart buttons, Unit/cost/meter context, Repair Codes, Labor/Vendor, Parts, Workshop execution, and audit/sync evidence. Decorative widgets without business action do not count.

## HARD GATE 7 - UI/UX MATRIX PER MODEL

Every browsable persistent model requires a declared UI purpose and appropriate form/list/search coverage. See the UI/UX matrix. Transient wizards require focused modal forms and explicit validation.

## HARD GATE 8 - SEARCH VIEW WAJIB

All browsable persistent models must have search views with business-relevant fields, filters, and group-bys. History header must support Unit, RO, Repair Code, Assembly, Cost Code, Vendor, Location, status, and date search.

## HARD GATE 9 - LIST VIEW ENTERPRISE QUALITY

Lists must expose identifiers, business status, dates, important measures, totals, optional columns, decorations where useful, and direct navigation buttons. A two-column scaffold list is a hard fail.

## HARD GATE 10 - SECURITY TIDAK BOLEH DIKALAHKAN UI

Backend ACLs, record rules, and method-level ownership protection are mandatory. UI invisibility is never security. History snapshot mutations must fail unless invoked by the internal owner token.

## HARD GATE 12 - CODE STYLE HUMAN FRIENDLY

Prefer explicit helper methods, short responsibility boundaries, domain terminology, comments explaining ownership decisions, and readable XML. Avoid code-golf, excessive abstraction, and generated one-liners where business maintenance suffers.

## HARD GATE 13 - COMMENTS YANG BERGUNA

Comments explain *why* ownership, immutability, synchronization, or compatibility decisions exist. Do not narrate obvious syntax.

## HARD GATE 14 - CODEX RETRY LIMIT

A Codex implementation attempt is bounded to **maximum 2 repair retries per failure class**. If the same class still fails, stop and report: exact error, files changed, hypothesis, evidence, and next human decision. Never start nested Codex and never loop until tests pass by deleting functionality.

## HARD GATE 15 - ENTERPRISE COMPLETENESS MATRIX

Release cannot be called complete unless the completeness matrix has evidence for: functional parity, data ownership, lifecycle, search/list/form UX, smart/action/One2many buttons, security, multi-company, reports, analytics, synchronization, tests, static validation, and runtime acceptance status.

## Codex bounded-worker contract

Codex MAY: implement a named defect, add a missing test, repair an Odoo 19 API mismatch, fix XML/XPath, or complete an item already specified by these artifacts.

Codex MUST NOT: redesign ownership, delete models/fields to make tests green, remove reports/views/security, weaken ACLs, add later-addon dependencies, introduce Core247, change the backup rule, or retry without bound.

