# QueryOne — Full Structural Inventory

This inventory is the acceptance artifact for **Hard Gate 4 — Full Structural Inventory**.

## Root

| Item | Purpose |
|---|---|
| `__manifest__.py` | Odoo 19 addon identity, dependencies and load order |
| `__init__.py` | package imports |
| `README.md` | operator/developer overview |
| `AGENTS.md` | implementation-agent hard gates |

## Persistent models

| Model | File | Purpose |
|---|---|---|
| `queryone.query.category` | `models/query_category.py` | hierarchical query categories |
| `queryone.query.tag` | `models/query_tag.py` | reusable tags |
| `queryone.query.parameter` | `models/query_parameter.py` | typed runtime parameters |
| `queryone.query` | `models/query.py` | versioned approved execution definition |
| `queryone.query.execution` | `models/query_execution.py` | immutable-style execution audit |
| `queryone.query.result` | `models/query_result.py` | bounded result preview metadata |
| `queryone.scenario` | `models/scenario.py` | scenario definition and lifecycle |
| `queryone.scenario.step` | `models/scenario_step.py` | deterministic ordered scenario step |
| `queryone.scenario.run` | `models/scenario_run.py` | scenario execution run/audit |
| `queryone.demo.record` | `models/demo_record.py` | provenance and reset ownership registry |
| `queryone.execution.policy` | `models/execution_policy.py` | environment/mode/operation policy |
| `res.config.settings` extension | `models/res_config_settings.py` | global QueryOne safety settings |

## Service models

| Service | File | Boundary |
|---|---|---|
| `queryone.validator` | `services/validator.py` | definition validation and classification |
| `queryone.policy.service` | `services/policy_service.py` | server-side authorization/environment guard |
| `queryone.sql.executor` | `services/sql_executor.py` | only allowed direct dynamic SQL boundary |
| `queryone.orm.executor` | `services/orm_executor.py` | normal ORM create/write/unlink |
| `queryone.handler.registry` | `services/handler_registry.py` | Python-owned bridge handler registry |
| `queryone.result.serializer` | `services/result_serializer.py` | safe JSON-compatible result serialization |
| `queryone.demo.registry` | `services/demo_registry.py` | provenance registration and safe reset |
| `queryone.execution.service` | `services/execution_service.py` | execution coordinator and audit |
| `queryone.scenario.runner` | `services/scenario_runner.py` | deterministic no-retry scenario orchestration |

## Wizards

| Wizard | Purpose |
|---|---|
| `queryone.execute.wizard` | typed runtime parameter input and preview/execute handoff |
| `queryone.confirm.write.wizard` | explicit write confirmation |
| `queryone.scenario.run.wizard` | scenario parameters and RUN confirmation |
| `queryone.scenario.reset.wizard` | provenance reset confirmation |

## Views

Every primary persistent list model exposed by an action has an explicit search view. Query and Scenario forms contain statusbars and business-relevant header actions. Query, Scenario and Run forms expose smart navigation. One2many rows provide direct context actions where useful.

View files:

```text
query_category_views.xml
query_tag_views.xml
query_views.xml
query_execution_views.xml
query_result_views.xml
scenario_views.xml
scenario_run_views.xml
demo_record_views.xml
execution_policy_views.xml
execute_query_wizard_views.xml
confirm_write_wizard_views.xml
scenario_run_wizard_views.xml
scenario_reset_wizard_views.xml
res_config_settings_views.xml
queryone_menus.xml
```

## Security

```text
security/queryone_security.xml
security/ir.model.access.csv
```

Security groups:

```text
QueryOne Viewer
QueryOne Query User
QueryOne Operator
QueryOne Manager
QueryOne Administrator
```

Record rules cover definitions, parameters, executions, results, scenarios, steps, runs and provenance. UI groups are only presentation helpers; services re-check authority server-side.

## Data

```text
data/queryone_sequences.xml
data/queryone_categories.xml
data/queryone_policies.xml
data/queryone_parameters.xml
data/queryone_cron.xml
```

## Tests

```text
tests/common.py
tests/test_query_validation.py
tests/test_query_security.py
tests/test_sql_execution.py
tests/test_orm_execution.py
tests/test_scenario.py
tests/test_reset.py
```

## Documentation and hard gates

```text
docs/QueryOne_Master_Specification_Odoo19CE.md
docs/ENTERPRISE_DEVELOPMENT_GUARDRAIL.md
docs/ENTERPRISE_COMPLETENESS_MATRIX.md
docs/UI_UX_MATRIX.md
docs/STRUCTURAL_INVENTORY.md
```

## Explicit exclusions

The inventory intentionally contains no:

- arbitrary Python execution field;
- shell execution;
- DDL execution path;
- remote database credential manager;
- business-suite dependency in the QueryOne core;
- unbounded retry worker;
- generic dynamic call to an arbitrary database-stored model/method name.

- `docs/IMPLEMENTATION_SCOPE.md` — implemented-vs-deferred release boundary.
- `docs/BRIDGE_HANDLER_API.md` — controlled bridge handler extension contract.
