
# FleetOne Security — Enterprise Completeness Matrix

| Gate | Source/static status | Runtime status | Notes |
|---|---|---|---|
| Project identity | PASS | N/A | FleetOne / addon #2 / Odoo 19 CE |
| Original active inventory | PASS | N/A | 29 active files, 0-prefix excluded |
| Model identity preservation | PASS | PENDING | Fail-closed source comparison |
| Field preservation | PASS | PENDING | 144 original declarations preserved |
| Method preservation | PASS | PENDING | 69 original methods preserved |
| XML ID preservation | PASS | PENDING | Source IDs preserved; legacy category IDs get post-init aliases |
| ACL ID preservation | PASS | PENDING | 5 original IDs retained |
| Odoo 19 group API | PASS | PENDING | no active `groups_id`, `trans_implied_ids`, `res.groups.category_id` assumptions |
| Odoo 19 SQL constraints | PASS | PENDING | legacy `_sql_constraints` = 0; `models.Constraint` used |
| Dependency direction | PASS | PENDING | only predecessor FleetOne dependency is `fleetone_base`; no Core247 |
| Backend security boundary | PASS source review | PENDING | method guards + ACL/rules; runtime matrix still required |
| Privilege escalation prevention | PASS source review | PENDING | FleetOne groups do not imply `base.group_system` |
| Multi-company rules | PASS source review | PENDING | runtime behavioral test required |
| Portal/public exposure | PASS source review | PENDING | no ACL; deny rules; runtime behavior required |
| Professional list/form/search | PASS | PENDING | Role, Matrix, Review, Review Line, Audit |
| Search view hard gate | PASS | PENDING | all independently browsed Security models covered |
| Semantic buttons/statusbars | PASS | PENDING | real workflow only |
| FleetWise Security Group parity | PASS source design | PENDING | company/department/location + allowed/read-only semantic mapping |
| FleetWise Security User parity | PASS source design | PENDING | standard Odoo user/auth + FleetOne role assignment |
| Meaningful test source | PASS | NOT RUN | tests are not counted as executed |
| Static validator | PASS after final packaging check | N/A | deterministic no-DB validator |
| Fresh install | N/A | NOT RUN | must be executed on Windows Odoo |
| Upgrade | N/A | NOT RUN | must be executed on Windows Odoo |
| Tagged tests | N/A | NOT RUN | must show positive executed-test count |
| Post-upgrade functional smoke | N/A | NOT RUN | separate runtime gate |
| Production runtime ready | N/A | NO / NOT CLAIMED | requires runtime evidence |

Source completeness and runtime completeness are deliberately separate. A green source matrix does not authorize a runtime PASS claim.

