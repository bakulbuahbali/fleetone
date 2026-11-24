# QueryOne 19.0.1.0.3 — Release Verification

**Release date:** 2026-11-01  
**Target:** Odoo 19 Community Edition  
**Addon:** `queryone`  
**Status:** **SOURCE-READY / STATIC-PASS / NATIVE-RUNTIME-PENDING**

## Evidence Completed in the Build Environment

- Python AST/compile gate: PASS.
- Enterprise guardrail verifier: PASS.
- XML parser gate: PASS for all shipped XML files.
- Odoo 19 search-view structural gate: PASS — direct structural `<group>` elements inside search views carry no unsupported attributes.
- Plain-model field parameter gate: PASS — no unsupported `tracking=` parameter remains in QueryOne core models.
- Odoo 19 list-view syntax gate: PASS (`<list>`, no legacy `<tree>` in runtime XML).
- Odoo 19 security-group gate: PASS (`res.groups.privilege` + `privilege_id`; no `category_id` on `res.groups`).
- Local XML ID/reference cross-check: PASS.
- Local QueryOne view-field/button-to-model cross-check: PASS.
- Explicit search-view gate for exposed QueryOne list actions: PASS.
- Execution-policy matrix: PASS — all 40 environment/mode/operation combinations are defined.
- Hard Gate 0 through Hard Gate 15 documentation gate: PASS.
- No arbitrary `eval()` / `exec()` / shell/subprocess execution: PASS.
- No manual application `commit()` / `rollback()` control: PASS.
- No blind `while True` runtime retry loop: PASS.
- Direct SQL boundary: PASS — runtime direct SQL is isolated to `services/sql_executor.py`.
- Fail-safe installation defaults: PASS — Production environment, raw SQL write OFF, scenario reset OFF.
- Read-lane SQL side-effect guard: PASS — blocks SELECT INTO, row-locking SELECT, known sequence/backend/advisory-lock helpers, and EXPLAIN ANALYZE.
- Reset-safe provenance contract: PASS — resettable demo handlers must declare `reset_safe=True`; updated-existing provenance is rejected.
- Generic ORM provenance boundary: PASS — x2many command workflows are routed to registered bridge handlers.
- Source style gate: PASS — no Python source line above 119 characters in models/services/wizards/tests at packaging time.

## Native Odoo 19 Runtime Evidence

The build container does **not** contain an Odoo runtime (`import odoo` is unavailable), so the following are deliberately not claimed as PASS:

- clean Odoo 19 CE install;
- module upgrade on an installed QueryOne database;
- execution of the shipped Odoo `TransactionCase` tests;
- live webclient opening of every list/form/search/wizard;
- live PostgreSQL transaction/timeout behavior under Odoo;
- real bridge-addon registered-handler integration.

These items remain **RUNTIME-PENDING** until executed in the target Odoo 19 CE environment. Static PASS must never be relabeled as native runtime PASS.

## Mandatory Native Acceptance Before Production Sign-off

1. Install `queryone` on a clean Odoo 19 CE test database.
2. Upgrade `queryone` with `-u queryone` on an installed test database.
3. Run QueryOne native tests with Odoo test mode enabled.
4. Open all QueryOne menus, list/form/search views, settings, and wizards.
5. Exercise approved SELECT with parameters and verify result truncation.
6. Verify raw SQL write is blocked by fresh-install defaults.
7. Switch explicitly to Test/Demo and validate controlled write behavior.
8. Run ORM Create and verify normal Odoo access/business logic is used.
9. Run whole-scenario atomic failure and verify business rollback + audit evidence.
10. Run provenance-owned demo reset and confirm non-demo data remains untouched.
11. Verify QueryOne Viewer/User/Operator/Manager/Administrator roles with separate users.
12. Verify Production environment blocks SQL writes, ORM Delete and scenario reset as designed.

## Packaging Integrity

See `RELEASE_FILE_SHA256SUMS.txt` for per-file source hashes. The outer ZIP checksum is distributed beside the package as a separate `.sha256` file.

## Runtime Evidence Incorporated in 19.0.1.0.3

The first native install attempt of 19.0.1.0.0 reached QueryOne view loading and failed on the Odoo 19 search-view Relax NG rule because legacy `<group expand="0" string="Group By">` syntax remained in the package. The same run also reported an unsupported `tracking` parameter on `queryone.query.name`. Those two defects were repaired in 19.0.1.0.1 and are preserved by regression gates in 19.0.1.0.3.

A successful native Odoo install/upgrade after this repair is still required before changing the release status from `NATIVE-RUNTIME-PENDING`.


## Runtime Repair V2 — 19.0.1.0.2

User runtime evidence from Odoo 19.0.20251007 showed `ValueError: External ID not found in the system: queryone.company_id` while loading `views/query_views.xml`. Root cause: the SQL editor placeholder contained `%(company_id)s`; Odoo XML conversion interpreted this as external-ID interpolation. The placeholder is now neutral text and the guardrail rejects `%(` in all XML files.

## Runtime Repair V3 — 19.0.1.0.3

The user's next native install progressed through earlier repaired views and then failed validating `queryone.query.form` because the primary `company_id` field on `queryone.query` used `check_company=True`. Odoo 19 explicitly requires the main `company_id = Many2one('res.company')` field not to use that flag. The same latent defect also existed on `queryone.scenario.company_id`, so both were corrected together. A static AST gate now prevents recurrence.
