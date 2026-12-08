# V2 workspace upgrade

See [upgrade and acceptance notes](docs/V2_WORKSPACE_UPGRADE_ID.md) for 19.0.2.0.0.

# QueryOne for Odoo 19 CE

QueryOne is a **controlled technical data platform** for Odoo 19 Community Edition. It is intentionally separated from business applications such as FleetOne, ClinicOne, OneHR, EAM, and ManufactureOne.

QueryOne is not a generic `Text -> cr.execute()` utility. Its purpose is to provide a governed execution boundary with validation, policy, approval, environment protection, audit, result limits, ORM execution, registered handlers, demo scenarios, provenance, and safe-reset ownership.

## Baseline

- Product: **QueryOne**
- Addon: `queryone`
- Version: `19.0.1.0.3`
- Odoo target: **19 Community Edition**
- Database: PostgreSQL through the active Odoo environment
- Architecture baseline: `docs/QueryOne_Master_Specification_Odoo19CE.md`
- Guardrails: `AGENTS.md` and `docs/ENTERPRISE_DEVELOPMENT_GUARDRAIL.md`

## Core capabilities

### Controlled query definitions

A QueryOne definition has a lifecycle:

```text
Draft -> Validated -> Approved -> Executable
```

Material definition changes invalidate an existing approval and increment the definition version.

Supported modes:

```text
SQL
Odoo ORM
Registered Handler
```

Supported SQL operations in the normal runtime:

```text
SELECT
INSERT
UPDATE
DELETE
```

DDL, privilege statements, arbitrary Python, shell commands, and arbitrary model methods are outside the normal QueryOne runtime.

### SQL safety boundary

Raw SQL is centralized in `services/sql_executor.py`.

The SQL path applies:

- exactly one statement per definition;
- SELECT-side-effect guard (`SELECT INTO`, row-locking SELECT, sequence/backend/advisory-lock helpers, `EXPLAIN ANALYZE`);
- structural classification;
- operation/type consistency;
- named bind parameters;
- policy-controlled row limits;
- transaction-local statement timeout;
- transaction-local lock timeout;
- production protection;
- approval checks;
- execution audit;
- ORM cache invalidation after writes.

Raw SQL writes are intentionally a privileged path. Business-record creation should normally use ORM or a registered application handler.

### ORM mode

ORM mode supports:

- Create;
- Write;
- Delete, when globally and locally permitted.

Normal Odoo access checks and business methods remain in the path. QueryOne does not globally `sudo()` business CRUD. Generic ORM values deliberately reject One2many/Many2many command payloads; multi-record relational workflows belong in a registered bridge handler where provenance can be explicit.

### Registered handlers

Complex business demo generation belongs in application bridge addons, for example:

```text
queryone
    ^
fleetone_demo
```

A bridge addon extends `queryone.handler.registry` in Python and registers a controlled handler code. QueryOne never executes Python text stored in a database field.

This is the recommended mechanism for:

- deterministic demo data;
- application-specific stable keys;
- idempotent Skip/Update reruns;
- business workflows requiring multiple ORM operations.

### Scenario engine

Scenarios compose approved definitions into ordered enterprise demo/setup/repair/migration workflows.

Features include:

- ordered steps;
- required/optional steps;
- stop-on-error;
- simple parameter conditions without `eval()`;
- step-atomic or whole-scenario atomic execution;
- rerun policies;
- scenario run history;
- provenance registry;
- controlled reset.

For `Skip Existing` or `Update Existing`, generic ORM Create is deliberately rejected. The bridge addon must provide a registered handler with a real application stable-key/idempotency contract.

### Provenance-aware reset

QueryOne does not delete records because their name contains `DEMO`.

Created business records are tracked in `queryone.demo.record`. Reset operates only on records with QueryOne ownership provenance, in reverse creation order, through normal ORM security.

### Audit

Every execution attempt can be recorded as:

```text
Running
Success
Failed
Blocked
Rolled Back
Cancelled
```

Audit stores the definition snapshot, version, checksum, parameters with sensitive values masked, user, company, database, environment, operation, risk, duration, result metadata, and error information.

## Security roles

QueryOne defines these roles:

```text
Viewer
Query User
Operator
Manager
Administrator
```

UI visibility is never treated as the security boundary. Execution services perform server-side group, approval, policy, environment, operation, and limit checks.

## Environment guard

Environments:

```text
Development
Test
Demo
Staging
Production
```

Production defaults are deliberately restrictive. SQL writes, ORM delete, and demo reset are not enabled simply because a button is visible.

## Enterprise UI

The addon contains professional Odoo 19 views including:

- action buttons;
- statusbars;
- smart buttons;
- enterprise list views;
- explicit search views;
- one2many row buttons;
- guided execution and confirmation wizards;
- readonly audit/result views;
- QueryOne settings integrated into Odoo Settings.

See `docs/UI_UX_MATRIX.md`.

## Source layout

```text
queryone/
├── models/       # persistent definitions, audit and provenance models
├── services/     # validation, policy, SQL/ORM execution and scenario orchestration
├── wizard/       # explicit human confirmation and parameter input
├── views/        # Odoo 19 list/form/search UI
├── security/     # groups, ACLs and record rules
├── data/         # sequences, policies, defaults and cleanup cron
├── tests/        # native Odoo transaction tests
├── scripts/      # static hard-gate verification
└── docs/         # architecture and enterprise guardrails
```

## Development guardrail

`AGENTS.md` is written as a hard gate for Codex/implementation agents. The agent is an implementation worker, not the architect. It may not silently simplify the approved architecture, remove existing capabilities, weaken security, or retry indefinitely.

Static gate:

```bash
python3 -m compileall -q queryone
python3 queryone/scripts/verify_guardrails.py
```

Native Odoo runtime acceptance is separate and mandatory before runtime sign-off:

```text
install queryone on a clean Odoo 19 CE database
upgrade queryone on an installed database
run QueryOne Odoo tests
open all primary views
exercise SELECT, ORM demo, blocked SQL write, scenario run and reset
```

A static PASS must never be reported as a native Odoo runtime PASS.

## Recommended bridge pattern

```text
queryone
├── fleetone_demo
├── clinicone_demo
├── onehr_demo
├── eam_demo
└── manufactureone_demo
```

Core QueryOne must not depend on those business suites.

## Important operational rule

QueryOne is a high-privilege technical addon. Install it only where its governance model is appropriate, assign roles deliberately, and keep production write switches disabled unless there is a reviewed operational need.

## Odoo 19 Dependency and Security Notes

`base_setup` is required only for the native Settings integration (`res.config.settings` view); QueryOne has no business-suite dependency. QueryOne Administrator intentionally implies Odoo **Settings / System Administrator** because global environment and execution-policy controls are system-level controls. Lower QueryOne roles do not receive that authority.

The release boundary is documented in `docs/IMPLEMENTATION_SCOPE.md`; roadmap features are not to be silently implemented, removed, or redesigned by an implementation agent.


## Fail-safe Installation Default

A fresh QueryOne install starts in **Production** environment mode with raw SQL write and scenario reset globally disabled. This is intentional deny-by-default behavior. A developer/demo administrator must explicitly select Development/Test/Demo and enable the required global switches before write scenarios are allowed.

## Bridge Handler Contract

Bridge addons extend `queryone.handler.registry._get_handlers()`. A handler entry must provide a trusted model, a private method named `_queryone_handler_*`, a risk level, and—when it is intended for a resettable Demo scenario—`reset_safe=True`. QueryOne still validates returned provenance at runtime; the flag is not a bypass.
