# QueryOne Runtime Repair Report — 19.0.1.0.3

## Runtime evidence

The user's Odoo 19 runtime rejected `queryone.query.form` while loading `views/query_views.xml` with:

```text
Unknown field "res.company.company_id" in domain of python field 'company_id'
```

## Root cause

`queryone.query.company_id` and `queryone.scenario.company_id` were declared as:

```python
fields.Many2one("res.company", check_company=True)
```

In Odoo 19 the main `company_id` field itself must **not** use `check_company=True`. That flag causes Odoo to add a default company domain against the comodel's `company_id`; `res.company` does not have a `company_id` field.

## Correction

The two primary company fields now use:

```python
company_id = fields.Many2one(
    "res.company",
    default=lambda self: self.env.company,
    index=True,
)
```

`_check_company_auto = True` remains enabled on shareable QueryOne models. `check_company=True` remains only on relational fields such as Scenario Step → Scenario/Query, whose target models actually expose `company_id`.

## Regression hard gate

The package verifier now AST-scans QueryOne models and wizards and fails if any direct `Many2one("res.company")` is declared with `check_company=True`.

## Scope preservation

No business functionality was removed. SQL/ORM/handler execution, policies, approval, audit, scenarios, provenance, reset, action buttons, statusbars, smart buttons, list/search views, and security roles are preserved.

## Runtime status

Static/package verification can be performed in the build environment. Native Odoo install/upgrade remains runtime-pending until exercised on the user's Odoo installation.
