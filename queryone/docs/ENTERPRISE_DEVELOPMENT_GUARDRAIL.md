# QueryOne Enterprise Development Guardrail

This document formalizes Hard Gate 0 through Hard Gate 15 in `AGENTS.md` as a release gate for human developers and Codex.

## Gate Status Convention

- **PASS** — evidence exists and requirement is met.
- **FAIL** — release must stop.
- **N/A** — not applicable, with written reason.
- **RUNTIME-PENDING** — static/source gate passed but native Odoo 19 runtime evidence is not yet available.

## Hard Gates

| Gate | Requirement | Release Evidence |
|---|---|---|
| 0 | Project Identity Preflight | manifest, namespace, dependency direction, architecture docs |
| 1 | Codex is not architect | `AGENTS.md`, ADR discipline |
| 2 | Existing Function Preservation | diff review + regression tests |
| 3 | Enterprise completeness | completeness matrix, not tests alone |
| 4 | Full Structural Inventory | file/model/view/security/test inventory |
| 5 | Human-friendly structure | separated models/services/wizards/views |
| 6 | Professional form design | statusbars, actions, smart buttons, warnings |
| 7 | UI/UX matrix per model | `UI_UX_MATRIX.md` |
| 8 | Search view mandatory | explicit search view for exposed lists |
| 9 | Enterprise list quality | operational columns, badges, ordering, row actions |
| 10 | Server security beats UI | ACL/rules + service policy + public action checks |
| 11 | Identifier/ORM naming safety | `queryone.*`, bind params, no remote DB, no dynamic identifiers |
| 12 | Human-friendly code style | readable Python/XML, Odoo 19 `<list>`; Odoo 19 search `<group>` grammar; no unsupported field parameters |
| 13 | Useful comments | security/transaction rationale comments |
| 14 | Retry limit | no blind runtime retries; Codex repair loop <= 3 |
| 15 | Enterprise completeness matrix | all applicable rows PASS before release |

## Non-negotiable QueryOne Security Boundaries

1. No arbitrary Python `eval()`/`exec()` execution.
2. No shell/subprocess execution.
3. No generic remote database connector.
4. No DDL in normal runtime.
5. No arbitrary ORM method dispatch.
6. SQL write is policy controlled and approval controlled.
7. ORM is preferred for business records.
8. Scenario reset deletes only provenance-owned records and uses normal target-model ORM permissions.
9. Failed operations use savepoints rather than manual database commit/rollback controls.
10. Audit/result/provenance system records are created through explicit internal boundaries.

## Odoo 19 Native View Compatibility Gate

For QueryOne search views, `<group>` is a structural container only. Do not reintroduce legacy attributes such as `expand="0"` or `string="Group By"`; the Odoo 19 search-view Relax NG rejects them during native module installation. QueryOne core models also must not use the `tracking` field parameter unless an approved architecture change adds the appropriate mail mixin/dependency. Both rules are enforced by `scripts/verify_guardrails.py`.


## Odoo 19 Runtime XML Loader Guard — Required under Hard Gates 8, 12 and 15

- XML views/data MUST NOT contain literal `%(...)s` or `%(...)d` interpolation tokens.
- Odoo's XML loader treats these tokens as XML-ID interpolation; a SQL bind example such as `%(company_id)s` can therefore be resolved as `queryone.company_id` during module installation.
- SQL bind syntax may be documented in Markdown/Python, but XML placeholders/help text must use neutral notation such as `[parameter: company_id]`.
- Static verification MUST fail if `%(` appears in a packaged QueryOne XML file.


## Odoo 19 Multi-Company Runtime Rule — Hard Gate Extension

- The primary `company_id = fields.Many2one("res.company")` field MUST NOT use `check_company=True`.
- `check_company=True` is reserved for other relational fields whose target model exposes a compatible `company_id`.
- Any direct `Many2one("res.company", check_company=True)` in QueryOne is a packaging failure.
