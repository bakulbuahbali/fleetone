# QueryOne — Enterprise Development Guardrail for Codex

This file is a **hard-gate implementation contract**. Codex is an implementation worker for QueryOne, not the product architect. The approved architecture is defined by `QueryOne_Master_Specification_Odoo19CE.md` and the shipped QueryOne design/docs. If a requested change conflicts with the approved architecture, Codex must stop the conflicting change and report the conflict instead of silently redesigning the product.

## PROJECT IDENTITY PREFLIGHT — HARD GATE 0

Before changing code, verify all of the following:

- Product: **QueryOne**.
- Technical addon: **`queryone`**.
- Platform: **Odoo 19 Community Edition**.
- Database: current Odoo PostgreSQL database through the active Odoo environment.
- Core positioning: generic technical platform, not a FleetOne/ClinicOne/OneHR/ManufactureOne business addon.
- Core dependency direction: business/demo bridge addon → QueryOne; never QueryOne → business suite.
- Normal business-data creation path: ORM first.
- Raw SQL: privileged, approved, policy controlled, audited.
- DDL, shell execution, arbitrary Python, and arbitrary method dispatch: prohibited.

If any identity item is unclear, do not invent a new identity.

## HARD GATE 1 — CODEX BUKAN ARCHITECT

Codex may implement an approved design, repair a concrete defect, add tests, or improve code readability without changing architecture. Codex must not:

- rename core models or product concepts on its own;
- collapse service boundaries for convenience;
- replace registered handlers with arbitrary method dispatch;
- remove approval/security/audit layers because tests are easier without them;
- introduce a new framework, dependency, or execution mode without an approved ADR;
- reinterpret a business bridge as core QueryOne logic.

Architectural change requires explicit human approval and an ADR update.

## HARD GATE 2 — EXISTING FUNCTION PRESERVATION

Before editing an existing file:

1. inventory its fields, methods, actions, views, security, and tests;
2. identify the smallest safe change;
3. preserve existing approved behavior unless the task explicitly changes it;
4. never delete a button, search filter, audit field, policy check, state, or security check merely because it appears unused;
5. regression tests must be added for repaired behavior.

## HARD GATE 3 — ENTERPRISE COMPLETENESS BUKAN SEKADAR TEST PASS

A green unit test is insufficient. A change is incomplete if it leaves any relevant layer unfinished:

- model;
- service;
- server-side authorization;
- transaction behavior;
- audit;
- list/form/search UI;
- action/menu;
- error handling;
- tests;
- documentation.

## HARD GATE 4 — FULL STRUCTURAL INVENTORY

Before implementation, inspect at minimum:

- `__manifest__.py`;
- model imports and service imports;
- target model(s);
- related security ACL/rules;
- related list/form/search views;
- data XML and sequences;
- related tests;
- guardrail/completeness docs.

Do not patch one layer while ignoring its dependent layers.

## HARD GATE 5 — HUMAN-FRIENDLY CODING STRUCTURE

Code must remain manually maintainable:

- one clear responsibility per file/class;
- short private helpers instead of giant actions;
- descriptive names;
- no clever metaprogramming for normal business logic;
- no hidden dynamic model/method dispatcher;
- constants near the code that uses them;
- explicit security boundaries;
- bridge-specific logic stays in bridge addons.

## HARD GATE 6 — PROFESSIONAL FORM DESIGN

Navigable business/technical forms must use enterprise-quality structure where relevant:

- meaningful header actions;
- statusbar for lifecycle models;
- smart buttons for related audit/history/provenance;
- grouped information architecture;
- notebook tabs only when they improve clarity;
- warnings for destructive actions;
- readonly audit evidence;
- no giant unstructured form.

## HARD GATE 7 — UI/UX MATRIX PER MODEL

For every persistent model touched, check the UI/UX matrix in `docs/UI_UX_MATRIX.md`. If a model is intentionally non-navigable, document why. Do not invent UI for internal-only services.

## HARD GATE 8 — SEARCH VIEW WAJIB

Every model exposed through an `ir.actions.act_window` list must have an explicit search view with useful fields, filters, and group-by options. No exposed list may rely only on Odoo's generic fallback search.

## HARD GATE 9 — LIST VIEW ENTERPRISE QUALITY

Exposed lists must provide relevant operational columns, optional columns for secondary detail, sensible ordering, badges/decorations where useful, and row actions only when they genuinely improve workflow.

## HARD GATE 10 — SECURITY TIDAK BOLEH DIKALAHKAN UI

Invisible buttons are not security. Every public action must re-check server-side authorization/state/policy as appropriate. Never rely on UI attributes to protect SQL, ORM write, scenario execution, reset, approval, or configuration.

Raw SQL bypasses ORM security; therefore it always requires QueryOne policy controls in addition to UI controls.

## HARD GATE 11 — DATABASE IDENTIFIER & ORM NAMING SAFETY

- Odoo model names use the `queryone.*` namespace.
- QueryOne core never accepts arbitrary remote database credentials.
- Dynamic ORM models must exist in the active registry and pass QueryOne validation.
- Dynamic SQL values use bound parameters, not string interpolation.
- Dynamic SQL identifiers are prohibited unless implemented through a reviewed identifier-safe mechanism.
- SQL operation type must match structural classification.
- One saved SQL definition = one statement.

## HARD GATE 12 — CODE STYLE HUMAN FRIENDLY

- PEP8-compatible Python formatting.
- Clear Odoo method names (`action_*` public UI, `_...` private service/helper).
- No unexplained one-line dense logic.
- No massive generic helper that obscures ownership.
- Keep destructive behavior explicit.
- Use Odoo 19 `<list>` syntax, not legacy `<tree>`.
- In Odoo 19 search views, structural `<group>` nodes must not carry legacy `expand` or `string` attributes.
- Do not use the `tracking` field parameter unless the owning model intentionally inherits the mail tracking mixin and the dependency is architecturally approved.

## HARD GATE 13 — COMMENTS YANG BERGUNA

Comments explain **why**, security boundaries, transaction intent, or non-obvious Odoo behavior. Do not comment obvious assignments. Security-sensitive `sudo()`, direct SQL, cache invalidation, provenance, and rollback decisions require useful comments.

## HARD GATE 14 — CODEX RETRY LIMIT

Codex must not become an endless retry machine.

- Maximum implementation repair loops for the same failing check: **3**.
- Each retry must be based on new concrete evidence.
- Never add blind retry loops to runtime code.
- No `while True` recovery pattern for query/scenario execution.
- Database lock/timeouts must fail safely; they are not retried indefinitely.
- After 3 unsuccessful repair attempts on the same root issue, stop changing architecture and report the unresolved evidence.

## HARD GATE 15 — ENTERPRISE COMPLETENESS MATRIX

Before declaring a change complete, update/check `docs/ENTERPRISE_COMPLETENESS_MATRIX.md`. Every applicable row must be PASS or explicitly N/A with reason.

## Mandatory acceptance commands

Run before packaging:

```bash
python3 -m compileall -q queryone
python3 scripts/verify_guardrails.py
```

When a real Odoo 19 CE runtime is available, also run install/upgrade and tagged tests. Static PASS is **not** permission to claim native runtime PASS.


### Odoo 19 company-field invariant
The primary `company_id = fields.Many2one("res.company")` field must never use `check_company=True`. Codex may use `check_company=True` only on other relational fields whose comodel has a compatible `company_id`. This is a hard runtime compatibility gate.
