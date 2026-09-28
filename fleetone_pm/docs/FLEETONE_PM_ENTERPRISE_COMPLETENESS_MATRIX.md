# FleetOne PM — Enterprise Completeness Matrix

| Area | Status | Evidence |
|---|---|---|
| Project identity / dependency order | SOURCE_COMPLETE | addon #20; only standard Odoo and #1–#19 predecessor contracts; no Core247; no #21+ executable dependency |
| Original active preservation | SOURCE_COMPLETE | 13 active original files inventoried; 2 digit-prefix backups excluded; exact Tracker payload and legacy ACL XML ID preserved |
| FleetWise PM Group / template parity | SOURCE_COMPLETE | unlimited group lines, EACH/AT, FLOATING/REGULAR, Service Level, five interval bases |
| Unit PM Schedule | SOURCE_COMPLETE | canonical `fleetone.vehicle.pm.schedule`, identity locks, baselines, live evidence, due state |
| Last Service initialization | SOURCE_COMPLETE | one-time historical baseline wizard + immutable `baseline` evidence |
| Due PM | SOURCE_COMPLETE | live Due Soon/Due/Overdue Search/List/Kanban and daily idempotent owner activity |
| PM completion/history | SOURCE_COMPLETE | immutable service evidence; normal completion chronology; AT one-time completion; FLOATING/REGULAR rescheduling |
| Meter continuity | SOURCE_COMPLETE | predecessor `current_effective_value` reused; no destructive meter-history rewrite |
| Fuel interval | SOURCE_COMPLETE | predecessor posted Fuel evidence only; configured UoM boundary |
| Create/Update Schedule | SOURCE_COMPLETE | auto-generation + manager wizard; update/suspend without history deletion |
| Future Repair bridge | SOURCE_COMPLETE | service package payload + object-token owner capability; no later hard dependency |
| Security | SOURCE_COMPLETE | Viewer/User/Auditor/Manager, 23 ACL rows, 5 company rules, backend authorization, immutable evidence, private tokens |
| Professional Form | SOURCE_COMPLETE | statusbar, smart buttons, body actions, evidence/history tabs, protected identity |
| Search / List UX | SOURCE_COMPLETE | 4 explicit Search views + 4 explicit List views, plus predecessor views extended |
| Kanban / Pivot / Graph | SOURCE_COMPLETE | 1 Kanban, 2 Pivot, 2 Graph |
| One2many / row actions | SOURCE_COMPLETE | template, completion and package row navigation/actions |
| Configuration | SOURCE_COMPLETE | Base PM buffers reused; PM Fuel/Other and group auto-sync settings added |
| Reports | SOURCE_COMPLETE | QWeb PM Schedule Card + Due PM List |
| Human-friendly code | SOURCE_COMPLETE | split business files, explicit helpers, ownership comments, no tutorial mega-file |
| Odoo 19 constraints | SOURCE_COMPLETE | 2 `models.Constraint`; zero active `_sql_constraints` |
| Prepared Odoo tests | SOURCE_COMPLETE | 53 test methods across core and security/UI suites, including all three runtime-regression families |
| Deterministic source validation | SOURCE_READY_FOR_RUNTIME | validator PASS; 25 Python files AST/compile; 17 XML parse |
| Windows Odoo install/registry | RUNTIME_FAILED_THREE_TIMES_REPAIRED_SOURCE | attempt 1 relational-domain failure; attempt 2 invalid date-filter default period; attempt 3 forbidden string-based inheritance selector; 19.0.2.0.3 ready for final retry |
| Tagged Odoo tests | RUNTIME_NOT_EXECUTED | prepared but not executed here |
| Upgrade/idempotency | RUNTIME_NOT_EXECUTED | requires deployed/disposable database |

Canonical repaired source status: **SOURCE_READY_FOR_WINDOWS_INSTALL_RETRY: YES**. The first user activation failed on the PM Group Schedule relational-domain/view-validation family and `19.0.2.0.1` repaired it. The second activation progressed farther and failed on `default_period="this_month"` in PM History; `19.0.2.0.2` repaired it. The third activation progressed farther again and failed because Meter Replacement inheritance selected a group by its translatable `string`; `19.0.2.0.3` replaces that with a stable technical-field anchor and audits all inherited PM views. This is not a runtime PASS, production, frozen, or move-ready claim.

Runtime evidence 2026-08-20: `USER_WINDOWS_INSTALL_ATTEMPT_1: FAIL`; `USER_WINDOWS_INSTALL_ATTEMPT_2: FAIL`; `USER_WINDOWS_INSTALL_ATTEMPT_3: FAIL`; `REPAIR_CYCLE_3_SOURCE_STATUS: READY_FOR_FINAL_RETRY`; `CODEX_RETRY_BUDGET: EXHAUSTED_AFTER_CYCLE_3`; `WINDOWS_ODOO_INSTALL_VALIDATED: NO`.

