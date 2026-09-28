# FleetOne License & Certification — Enterprise Completeness Matrix

| Area | Requirement | Current status | Evidence / boundary |
|---|---|---|---|
| Project identity | FleetOne standalone, addon #8, Odoo 19 CE | PASS | Guardrail / manifest |
| Active-source preservation | Ignore basename beginning `0`; preserve active business contracts | PASS | Original contract JSON + validator |
| Driver #7 handoff | License, Medical, Training reconciled | PASS | Driver handoff gate |
| Addon #9 License Type handoff | Complete shared License Type reclaimed early | PASS | `license_type_handoff_from_addon_9.json` |
| Model ownership | No Driver master duplication; no vehicle license/permit engine in #8 | PASS | Master Model Registry |
| Odoo 19 constraints | No legacy `_sql_constraints` | PASS | 8 `models.Constraint`; validator |
| Dependency direction | No #9/#10/#28 or Core247 hard dependency | PASS | Manifest dependency gate |
| Lifecycle integrity | Critical state/result transitions action-controlled in backend | SOURCE PASS | private internal lifecycle token + tests prepared |
| Multi-company security | allowed-company record rules + role ACLs | SOURCE PASS | security XML / ACL |
| UI security | UI visibility is not authorization boundary | SOURCE PASS | backend access methods |
| Professional forms | semantic statusbars/buttons/smart buttons/body actions | PASS | view inventory / UI matrix |
| Search views | explicit search for all independently browsed persistent models | PASS | 6 search views |
| Enterprise lists | Odoo 19 `<list>`, badges/decorations/operational columns | PASS | view files |
| Driver / HR / Contact integration | smart navigation + compliance status | PASS | inherited model/view files |
| Documents forward contract | no #10 dependency | PASS | integer handoff / attachments |
| Time Tracker forward contract | no #28 dependency | PASS | dynamic Training hook |
| Deterministic static validator | manifest/AST/XML/CSV/preservation/UI/ownership/tests | PASS | `scripts/validate_manifest.py` |
| Prepared Odoo tests | meaningful transaction tests | PREPARED, NOT EXECUTED | 38 test methods |
| Python compile | syntax/bytecode compile | PASS when final packaging check runs | build evidence |
| XML parse | all XML parseable | PASS when final packaging check runs | build evidence |
| Fresh Windows install | real Odoo registry/database | **PENDING** | user runtime required |
| Upgrade existing DB | real Odoo upgrade | **PENDING** | user runtime required |
| Post-install test execution | Odoo test runner | **PENDING** | user runtime required |
| Role/security smoke | actual users/groups in database | **PENDING** | user runtime required |
| Production acceptance | business UAT/data migration/performance | **PENDING** | later acceptance phase |

`SOURCE_STATIC_VALIDATION: PASS` never means `WINDOWS_ODOO_INSTALL_VALIDATED: YES`.

## Runtime repair status — 2026-08-14

Real Windows Odoo 19 install evidence exposed an unsearchable non-stored computed Driver compliance field in the inherited search view. Version `19.0.2.0.1` adds explicit ORM search methods for the aggregate compliance Selection and downstream operational-compliance Boolean. Source/static validation is PASS after the repair; Windows install/upgrade remains PENDING until the user retests this package.

