# FleetOne Integration — Odoo 19 Community

`fleetone_integration` is addon **#38** in the published FleetOne dependency order. It is
the external transport/orchestration boundary above completed FleetOne owners #1–#37.
It provides secured webhooks, API authentication, GPS/IoT telemetry evidence, bounded
Fuel Pump and Meter ingestion, EDI acknowledgements, outbound synchronization, retry/dead
letter governance, immutable attempt/run evidence, and controlled external publication.

## Ownership rule

Integration never becomes a second owner of Unit, Driver, Tracker, Meter, Fuel, Purchase,
Stock, Maintenance, Compliance, Alerts, Reporting or Dashboard records. External input is
normalized by a fixed adapter and then submitted through the named owner model under the
Channel **Run As User**. Owner ACLs, record rules, constraints and workflow methods remain
authoritative.

Important owner-safe examples:

- GPS/IoT positions become immutable `fleetone.integration.telemetry.message` evidence;
  they do **not** fabricate Tracker Transfers or overwrite Tracker current-location evidence.
- external odometer values call Meter's published
  `fleetone.vehicle.meter.create_reading_from_source(..., source="api")` service;
- Fuel Pump events resolve an active Fuel-owned Pump/Tank and create only a **Draft**
  `fleetone.fuel.ticket` with `source_kind="pump_import"`; validation/posting remains Fuel-owned;
- Purchase/Receipt acknowledgements update only Integration-owned EDI metadata on the
  Odoo transaction and never confirm/validate the owner workflow;
- completed Reporting evidence and active Dashboard aggregates can be published through
  fixed outbound adapters without mutating their immutable analytical evidence.

## Security boundary

Public webhook ingress is authenticated before evidence creation by API Key or HMAC-SHA256.
HMAC requests are timestamp-bounded. The endpoint enforces body-size and per-Channel rate
limits, idempotency, payload hashing, common credential redaction, and company isolation.
Outbound calls require an exact Allowed Host, HTTPS by default, and refuse redirects.
Credentials are never persisted in Event header/payload evidence.

Configuration uses fixed adapter selections and fixed field allow-lists. Arbitrary model
names, textual domains, Python expressions, `safe_eval`, dynamic imports and executable
mapping rules are intentionally not supported.

## Original source preservation

After applying the project rule that every digit-prefixed basename is a backup, the active
baseline contains 14 files and is largely Odoo tutorial scaffold. Two executable business
contracts are preserved exactly:

1. `fleetone.tracker.unit._prepare_external_integration_payload()` — all 10 original keys;
2. five original external-sync fields on `fleetone.tracker.rate` plus
   `_prepare_external_rate_payload()` and its predecessor `_prepare_rate_export_payload()`
   composition.

Historical ACL XML ID `access_fleetone_integration_fleetone_integration` is also retained
and safely repointed to the real Integration Event model.

## Enterprise UX

All ten owned persistent models have dedicated Odoo 19 Search/List/Form views. Operational
forms use real statusbars, lifecycle buttons, smart buttons, body-form actions and One2many
row navigation. Event, Telemetry and Sync evidence expose analytical Pivot/Graph/Kanban
views only where they improve operations rather than as decorative complexity.

## Runtime boundary

The package includes source/static validators and prepared Odoo tests. These do not equal
a Windows Odoo registry/runtime PASS. Fresh install, upgrade, controller/webhook calls,
HTTP transport, cron, security role matrix, QWeb rendering and end-to-end owner workflows
must still be executed in the target Odoo 19 Community environment.
