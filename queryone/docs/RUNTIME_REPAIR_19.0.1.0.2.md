# QueryOne Runtime Repair Report — 19.0.1.0.2

## Runtime Evidence

Target runtime reported by user:

- Odoo 19.0.20251007
- localhost:8070
- QueryOne previous package: 19.0.1.0.1

The 19.0.1.0.1 repair successfully progressed beyond `query_category_views.xml` and `query_tag_views.xml`. The next hard failure occurred while loading `views/query_views.xml`.

Observed exception:

```text
ValueError: External ID not found in the system: queryone.company_id
```

The traceback enters Odoo's XML `_eval_xml()` / `_process()` path and resolves `company_id` through `id_get()`, confirming XML-ID interpolation rather than a missing QueryOne model field.

## Root Cause

The SQL editor field used this XML placeholder:

```xml
placeholder="SELECT id, name FROM res_partner WHERE company_id = %(company_id)s"
```

Within Odoo XML data loading, `%(...)s` is an interpolation token that is resolved as an External ID. Because the XML file belongs to module `queryone`, `%(company_id)s` was resolved as `queryone.company_id`, which does not exist.

This is an XML packaging defect. It is not an SQL engine defect and it is not a missing `company_id` field.

## Correction

The placeholder is now neutral UI text:

```xml
placeholder="SELECT id, name FROM res_partner WHERE company_id = [parameter: company_id]"
```

Actual SQL definitions continue to use QueryOne's parameter binding rules at runtime. The repair does not weaken parameterization.

## Hard-Gate Improvement

`verify_guardrails.py` now fails if any QueryOne XML file contains `%(`.

This prevents Python/psycopg named-bind examples from being embedded literally into Odoo XML data where they can be interpreted as XML-ID substitutions.

## Scope Preservation

No enterprise capability was removed or simplified. Preserved:

- query lifecycle and approval;
- SQL execution policy;
- ORM execution;
- registered handlers;
- scenario orchestration;
- provenance and safe reset;
- audit trail;
- action buttons;
- statusbars;
- smart buttons;
- One2many controls;
- security groups and environment protection;
- 15 Enterprise Development Hard Gates.

## Separate Environment Warning

The supplied Odoo log also reports PostgreSQL server version 12.4 while that Odoo 19 runtime states a minimum of PostgreSQL 13. This is not the cause of the QueryOne XML parse failure but should be treated as a separate platform compatibility risk.

## Validation Status

Static source validation: PASS.

Native Odoo 19.0.20251007 install/upgrade validation: REQUIRED on the user's runtime after deploying this repair.
