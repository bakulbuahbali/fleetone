# QueryOne — Implementation Scope Contract

## Purpose

This file is a hard boundary between **the release implemented now** and features that the Master Specification itself marks as future phases. A coding agent must not silently collapse the architecture, and it must not expand future roadmap items without an explicit user instruction.

## Release Identity

- Product: QueryOne
- Technical addon: `queryone`
- Odoo target: 19 Community Edition
- Release: `19.0.1.0.3`
- Architecture role: generic controlled technical data platform

## Implemented baseline carried into 19.0.1.0.3

- Odoo 19 privilege-based security hierarchy.
- Query definitions and typed parameters.
- Draft → Validated → Approved lifecycle.
- SQL SELECT / INSERT / UPDATE / DELETE, policy-gated.
- Single-statement validation and dangerous statement blocking.
- Bind parameters; no user-value SQL concatenation.
- ORM Create / Write / Unlink with normal access checks.
- Registered-handler extension boundary; no arbitrary Python stored in database.
- Environment policy: Development / Test / Demo / Staging / Production.
- Execution timeout, lock timeout and bounded result rows.
- Immutable-style execution audit and query-definition snapshots.
- Scenario, scenario step, scenario run and atomicity controls.
- Provenance registry for scenario-owned created records.
- Safe reset of provenance-owned records only.
- Rerun policy controls and idempotency guardrails.
- Human-friendly enterprise forms, list/search views, statusbars, smart buttons, header actions and One2many actions.
- Configuration page, execution policies and retention cleanup cron.
- Native Odoo TransactionCase test suite source.
- Static enterprise guardrail verifier.

## Deliberately Deferred by the Master Specification

These are **not missing through simplification**. They are roadmap items explicitly identified as future / later milestone capabilities in the Master Specification:

- full SQL IDE / syntax-highlighting editor;
- Database Explorer;
- Odoo Model Explorer;
- CSV/XLSX export;
- visual query builder;
- scheduler model for arbitrary scheduled execution;
- monitoring/dashboard metrics;
- full query-version history model beyond immutable execution snapshots;
- QueryOne ↔ AlertOne bridge;
- business-suite demo addons such as `fleetone_demo`, `clinicone_demo`, `onehr_demo`, `eam_demo`, `manufactureone_demo`;
- remote database connection;
- DDL execution;
- arbitrary Python or shell execution.

## Architectural Non-Negotiables

1. QueryOne core must not depend on FleetOne, ClinicOne, OneHR, EAM, ManufactureOne, AlertOne, or another business suite.
2. Business demo generation belongs in bridge/demo addons and may use registered handlers.
3. Raw SQL writes are exceptional/high-privilege; ORM is preferred for business data.
4. Reset may only delete records whose ownership provenance is proven.
5. A future feature must be added without weakening the current security, audit, transaction, and provenance boundaries.


## Fail-safe Installation Default

A fresh QueryOne install starts in **Production** environment mode with raw SQL write and scenario reset globally disabled. This is intentional deny-by-default behavior. A developer/demo administrator must explicitly select Development/Test/Demo and enable the required global switches before write scenarios are allowed.

## Registered Handler Reset Contract

A bridge handler used by a resettable Demo scenario must declare `reset_safe=True` in the Python-owned handler registry. Runtime provenance permits `created` and `reused` ownership for such scenarios, but rejects `updated` ownership because QueryOne does not claim to restore arbitrary prior business values.

## Runtime Compatibility Repair 19.0.1.0.1

This corrective release preserves the approved architecture and repairs concrete Odoo 19 native-install evidence:

- Search-view `<group>` nodes no longer carry the legacy `expand` or `string` attributes rejected by the Odoo 19 Relax NG schema.
- `queryone.query.name` no longer passes the `tracking` field parameter because QueryOne intentionally does not inherit `mail.thread`.
- The static guardrail now fails packaging if either regression is reintroduced.

No business feature, security layer, workflow, model identity, or dependency direction was removed to obtain the repair.


## Runtime Compatibility Repair 19.0.1.0.2

- Runtime evidence from Odoo 19.0.20251007 reached `views/query_views.xml` after the 19.0.1.0.1 search-view repair.
- The SQL editor placeholder contained `%(company_id)s`; Odoo XML conversion treated this as an external-ID interpolation and attempted to resolve `queryone.company_id`.
- The placeholder now uses neutral notation `[parameter: company_id]`.
- The enterprise verifier now rejects `%(` in every packaged XML file.
- No business capability, security policy, scenario function, audit function, or provenance function was removed.

## Runtime Compatibility Repair 19.0.1.0.3

- removed invalid `check_company=True` from primary `company_id` fields on `queryone.query` and `queryone.scenario`;
- retained `_check_company_auto` and valid cross-model `check_company=True` relations;
- added AST regression gate for this Odoo 19 multi-company rule.
