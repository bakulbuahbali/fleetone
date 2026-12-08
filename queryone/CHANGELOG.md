## 19.0.2.0.0 — 2026-12-08

- Unified preview results, explicit readiness, direct continuation, simplified preparation and confirmation, wider forms and bold next actions. See docs/V2_WORKSPACE_UPGRADE_ID.md.

# 19.0.1.2.0 — Status-aware workflow

Contextual meanings, database impact, next actions, progress labels and status dictionaries. Result and wizard guidance. No execution engine or policy change.

# 19.0.1.0.5 — Execute wizard parameter persistence

Preserve readonly parameter identity across browser saves, derive canonical metadata on line creation, validate query ownership/completeness and carry confirmation wizard identity explicitly. Approval refresh retained. Eight ORM regression tests added; runtime pending.

# 19.0.1.0.4 — Approval form refresh

Validate/Approve success notifications now chain a form reload so the statusbar and Preview/Execute visibility reflect server state. Approval/security/policy/definition invalidation remain unchanged. Four ORM regression tests added; runtime pending.

# Changelog

## 19.0.1.0.3 — Odoo 19 Multi-Company Runtime Repair

- Fixed native Odoo 19 view validation failure: `Unknown field "res.company.company_id" in domain of python field 'company_id'`.
- Removed `check_company=True` from the primary `company_id = fields.Many2one("res.company")` fields on `queryone.query` and `queryone.scenario`, as required by Odoo 19 multi-company guidelines.
- Preserved `_check_company_auto = True` and preserved `check_company=True` on relational fields whose target QueryOne model actually carries a `company_id`.
- Added a static AST hard gate that rejects `check_company=True` on any direct `Many2one("res.company")` field in QueryOne models/wizards.
- Preserved the prior search-view, XML interpolation, security, audit, SQL/ORM/handler, scenario, and provenance repairs.
- Native install/upgrade validation on the user's Odoo runtime remains required after packaging.

## 19.0.1.0.2 — Odoo XML Interpolation Runtime Repair

- Fixed Odoo install failure in `views/query_views.xml`.
- Removed the literal `%(company_id)s` token from the SQL editor placeholder because Odoo's XML data loader interprets `%(...)s` as an External ID interpolation and attempted to resolve `queryone.company_id`.
- Added a hard static guard that rejects `%(` tokens in QueryOne XML data/view files.
- Preserved all QueryOne models, policies, security roles, scenario/audit/provenance functions, and enterprise UI controls.
- Runtime validation on the user's Odoo 19.0.20251007 remains required after packaging.

## 19.0.1.0.1 — 2026-11-01

Odoo 19 native-install compatibility repair based on runtime evidence.

- repaired all QueryOne search-view grouping blocks for Odoo 19 Relax NG: search `<group>` now has no legacy `expand` / `string` attributes;
- removed the unsupported `tracking` field parameter from `queryone.query.name` because QueryOne intentionally does not depend on `mail.thread`;
- strengthened the static guardrail so legacy search-group attributes and unsupported `tracking=` usage fail packaging;
- preserved all approved QueryOne models, services, security, workflows, buttons, search filters, audit, scenarios, and demo provenance behavior.

## 19.0.1.0.0 — 2026-11-01

Initial enterprise baseline for Odoo 19 CE.

- controlled SQL SELECT/INSERT/UPDATE/DELETE definitions;
- ORM create/write/unlink definitions;
- Python-owned registered handler extension point;
- validation, approval, risk and environment policy;
- typed bind parameters;
- execution audit and bounded result previews;
- step/scenario atomic orchestration;
- demo-data provenance and controlled reset;
- Odoo 19 enterprise list/form/search views, statusbars, smart buttons and wizards;
- five-level security role model;
- 16 numbered Enterprise Development Hard Gates (Hard Gate 0 through 15);
- static source verifier and native Odoo TransactionCase regression suite;
- fail-safe fresh-install defaults: Production environment, raw SQL write OFF, scenario reset OFF;
- Odoo 19 `res.groups.privilege` security hierarchy;
- reset-safe registered-handler contract and provenance enforcement;
- conservative SELECT side-effect guards;
- generic ORM x2many side effects routed to registered bridge handlers.

## 19.0.1.1.0 — Guided Workflow
- Persistent state-aware guidance on definition, scenario, execution, result and run forms.
- Related Scenarios and Review Results navigation under existing ACLs and record rules.
- Escaped bounded result table; retain raw JSON.
- Visible execution failure details on run and execution forms; no privilege escalation.
- Confirmation and parameter instructions in Indonesian; no runtime security policy changes.
- Native regression tests supplied; runtime verification pending.
