# QueryOne Enterprise Completeness Matrix

Current source baseline: `19.0.1.0.4`; approval refresh fix, runtime validation still pending.

| Area | Requirement | Status | Evidence / Note |
|---|---|---|---|
| Identity | Addon is `queryone` on Odoo 19 CE | PASS | manifest + namespace |
| Architecture | Core is business-agnostic | PASS | no FleetOne/ClinicOne dependency |
| Architecture | Models/services/wizards separated | PASS | directory structure |
| SQL | SELECT support | PASS | `services/sql_executor.py` |
| SQL | INSERT/UPDATE/DELETE controlled | PASS | validator + policy + confirmation |
| SQL | One statement only | PASS | conservative scanner |
| SQL | Bind parameters | PASS | named placeholder contract |
| SQL | DDL blocked | PASS | validator denylist |
| SQL | Read-lane side-effect guards | PASS | blocks SELECT INTO, row-locking SELECT, sequence/backend/advisory-lock helpers, EXPLAIN ANALYZE |
| SQL | Full-table update/delete hard gate | PASS | top-level WHERE validation + admin flag |
| ORM | Create/Write/Unlink | PASS | `services/orm_executor.py` |
| ORM | Normal access rights retained | PASS | no sudo on business CRUD |
| ORM | Generic x2many side effects blocked | PASS | relational command workflows must use registered handlers |
| Handler | No arbitrary method dispatcher | PASS | Python-owned registered handler registry |
| Security | Role hierarchy | PASS | five QueryOne groups |
| Security | ACL + record rules | PASS | security files |
| Security | Public UI actions re-check server side | PASS | validation/policy/services |
| Production | Explicit production guard | PASS | environment + policy + query opt-in |
| Transaction | Savepoint rollback | PASS | execution/scenario services |
| Transaction | No manual commit/rollback buttons | PASS | source guard |
| Audit | Successful execution audit | PASS | `queryone.query.execution` |
| Audit | Failed/blocked audit | PASS | execution service |
| Audit | Query snapshot + parameters | PASS | masked snapshot fields |
| Results | Bounded preview storage | PASS | result serializer + retention |
| Demo | Scenario/step/run | PASS | models + runner |
| Demo | Provenance ownership | PASS | `queryone.demo.record` |
| Demo | Safe reset by provenance | PASS | demo registry |
| Demo | Reset-safe registered handler contract | PASS | explicit `reset_safe=True` + runtime provenance enforcement |
| Demo | Stable-key collision protection | PASS | provenance registry |
| Demo | Generic idempotency guard | PASS | Skip/Update create requires registered handler |
| Concurrency | Concurrent scenario lock | PASS | unique running lock key |
| Performance | Row limit | PASS | policy enforced |
| Performance | Statement/lock timeout | PASS | transaction-local PostgreSQL settings |
| UI | Query professional form/list/search | PASS | views |
| UI | Scenario professional form/list/search | PASS | views |
| UI | Audit/result/provenance views | PASS | readonly enterprise views |
| UI | Action/Statusbar/Smart Buttons | PASS | query/scenario/execution/run forms |
| UI | Button in One2many | PASS | scenario step + parameter restore default |
| Coding | Human-friendly structure | PASS | small responsibility-focused files |
| Coding | No arbitrary eval/exec/shell | PASS | static guard script |
| Coding | No blind retry loops | PASS | static guard script |
| Testing | Python compile | PASS (static) | packaging gate |
| Testing | XML parse | PASS (static) | packaging gate |
| Testing | Guardrail static verifier | PASS (static) | `scripts/verify_guardrails.py` |
| Testing | Native Odoo 19 install | RUNTIME-PENDING | requires user's Odoo 19 CE runtime |
| Testing | Native Odoo 19 upgrade | RUNTIME-PENDING | requires user's Odoo 19 CE runtime |
| Testing | Native Odoo tests | RUNTIME-PENDING | requires user's Odoo 19 CE runtime |

A release must never convert `RUNTIME-PENDING` into `PASS` without real runtime evidence.


## Deliberate Future-Phase Items

| Capability | Master Spec Status | Release 19.0.1.0.3 | Decision |
|---|---|---|---|
| Database Explorer | Future / Phase 4 | DEFERRED BY SPEC | Keep read-only when implemented |
| Odoo Model Explorer | Future / Phase 4 | DEFERRED BY SPEC | Developer experience enhancement |
| CSV/XLSX Export | Milestone/Phase 4 | DEFERRED BY SPEC | Must honor row/sensitive-data policies |
| Full SQL IDE | Future | DEFERRED BY SPEC | Not required for controlled execution core |
| Scheduler | Future, not MVP | DEFERRED BY SPEC | Scheduled writes need separate security design |
| AlertOne Bridge | Optional Integration | DEFERRED BY SPEC | Separate `queryone_alertone` addon |
| Business Demo Addons | Optional Integration | DEFERRED BY SPEC | Separate suite-specific addons |
| Remote DB / DDL / Arbitrary Python / Shell | Out of Scope / blocked | NOT IMPLEMENTED BY DESIGN | Security boundary |


## Fail-safe Installation Default

A fresh QueryOne install starts in **Production** environment mode with raw SQL write and scenario reset globally disabled. This is intentional deny-by-default behavior. A developer/demo administrator must explicitly select Development/Test/Demo and enable the required global switches before write scenarios are allowed.

## 19.0.1.0.4 — Approval UI Refresh

| Layer | Result | Evidence |
|---|---|---|
| Model | PASS (source) | Validate/Approve retain authority and state checks |
| Client action | PASS (source/payload) | notification params.next reloads statusbar/button state |
| List/form/search | PASS (source) | All views preserved; Preview still requires Approved |
| Security/policy/audit | PASS (unchanged source) | No bypass, forced state or role changes |
| ORM regression | RUNTIME-PENDING | Four new tests in test_approval_refresh.py |
| Browser | RUNTIME-PENDING | Needs real web client refresh/preview check |

## 19.0.1.0.5 — Parameter wizard persistence

| Layer | Status | Evidence |
|---|---|---|
| Source identity | PASS | Latest supplied snapshot QueryOne 19.0.1.0.4 |
| Wizard UI | PASS (source) | Hidden force-saved parameter/confirmation references |
| Server binding | PASS (source/isolated) | Canonical metadata, owner and complete parameter-set checks |
| Security / process | PASS (preserved source) | Existing ACL, policy, confirmation and audit retained |
| Approval refresh | PASS (preserved source) | Version .0.4 client reload retained |
| Regression | PASS (isolated) | 13 control-flow checks, not ORM/browser tests |
| ORM regression | RUNTIME-PENDING | Eight additional native tests supplied |
| Upgrade/browser | RUNTIME-PENDING | Requires actual Odoo runtime |
