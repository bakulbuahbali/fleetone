
# FleetOne Mobile — Odoo 19 Community

`fleetone_mobile` is addon **#39** in the authoritative FleetOne order. It is the secure
field/mobile/PWA boundary for drivers, technicians and supervisors, above completed
predecessors #1–#38 and below `fleetone_ai_predictive` #40. It never depends on #40.

## Business scope

The addon owns trusted Mobile Device registration, revocable signed Sessions,
idempotent Offline Sync evidence, Mobile Inbox evidence, Media evidence and GPS/heartbeat
evidence. It does **not** become the lifecycle owner of Assignment, Trip, Workshop,
Meter, Fuel, Alerts, Tracker, Unit or Driver.

Field operations call the secured predecessor service/action methods. A Mobile role alone
never grants a Trip, Workshop, Fuel, Meter or Alerts role. Bearer authorization re-enters
Odoo as the paired real `res.users` record, so predecessor ACLs, record rules and backend
action guards remain authoritative.

The dispatcher is a fixed 13-operation whitelist: Assignment Start/Hold/Resume; Trip
Inspection Post/Start/Complete; Workshop Start/Pause/Complete; Meter Reading; Fuel Draft;
Alert Acknowledge/Resolve. There is no arbitrary model/method RPC, `safe_eval`, dynamic
`getattr`, textual-domain execution or client-defined Python.

## Compatibility preservation

The active original `fleetone.tracker.unit._prepare_mobile_bridge_payload()` is preserved
exactly with all eight original keys. The historical Mobile ACL XML ID is retained on a
real Mobile model. Every digit-prefixed basename is excluded. Legacy `_sql_constraints`
is forbidden; Odoo 19 `models.Constraint` is used for Mobile-owned uniqueness constraints.

Exact owner reconciliation includes Trip Inspection values `pretrip/posttrip`, Trip
Inspection field `comment`, Meter source `api`, and an explicit FleetOne Driver → linked
`hr.employee` bridge for Fuel Drafts. Mobile refuses Fuel `pump_import`, which remains an
Integration/Fuel owner workflow.

## PWA and security

The package includes a PWA shell/service worker for pairing, workspace bootstrap,
Inbox and trusted-session use. Raw access/refresh tokens are not persisted in Odoo and
are stored only in browser `sessionStorage`; Device UUID is non-secret browser identity.
Pairing uses an assigned user, expiring one-time code, Device UUID hash, custom header and
same-origin guard. Refresh rotates credentials without extending the absolute refresh
Session expiry.

## Validation boundary

The package includes deterministic source validation, latest-predecessor validation,
35-class negative mutation testing and 46 prepared Odoo test methods. Prepared tests are
not claimed as executed against the user's Windows Odoo service/database. Fresh install,
upgrade, HTTP/PWA, role matrix and workflow acceptance remain separate runtime gates.

## Odoo 19 runtime repair 19.0.2.0.1

Odoo 19 removed `get_module_resource` from `odoo.modules.module`. FleetOne Mobile now reads its service-worker and web-manifest text assets through `odoo.tools.file_open`, preserving the same public PWA routes and headers while remaining addons-path aware on Windows and POSIX deployments.



## Digital Inspections 19.0.3.0.0

This full addon is included in the seven-addon Digital Inspections batch. Read README_UPGRADE_ID.md, MANUAL_DIGITAL_INSPECTIONS_ID.md and UAT_DIGITAL_INSPECTIONS_ID.md in the package root. AlertOne integration is deferred. Runtime acceptance on the target Odoo 19 database is required.
