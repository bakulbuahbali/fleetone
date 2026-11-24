



# FleetOne Vehicle — Source Validation Evidence

Generated and validated on 14 Aug 2026. This is **source/static evidence only**.

## Executed gates

- Python AST parse: PASS
- Python bytecode compile (`compileall`): PASS
- Odoo 19 `models.Constraint` source contract: PASS
- Legacy `_sql_constraints` declarations: 0
- XML parse: PASS
- ACL CSV parse/header: PASS
- Manifest dependency/file existence: PASS
- Backup basename gate (any basename beginning with a digit): PASS
- Later-addon executable ownership leakage: NONE
- Core247 executable reference: NONE
- Professional Vehicle/Condition/Picture/Partner UI contract: PASS
- Neutral native Odoo Fleet model fallback for Unit-ID-only FleetOne creation: PASS source
- Odoo test methods discovered: 30

## Runtime boundary

Fresh install, upgrade, registry loading, access-rule behavior, view compilation in the real Odoo database, and transaction smoke tests remain PENDING until the user runs the package in Windows Odoo 19 CE. A static PASS must not be reported as production completion.





