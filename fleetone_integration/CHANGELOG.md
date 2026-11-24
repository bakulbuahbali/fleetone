# Changelog

## 19.0.2.0.2 — 2026-10-12 — Runtime Cleanliness R1

FontAwesome icon names; release validation metadata; release version; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.2.0.1

- Runtime repair for Odoo 19 Search View validation on `fleetone.integration.channel`.
- Replaced the `Failed Events` filter domain on computed non-stored `failed_event_count`
  with the equivalent owner-safe relational domain on `event_ids.state` for `failed` and
  `dead_letter` Integration Events.
- Added a static hard gate that rejects Search View domains using computed non-stored
  fields without an explicit `search=` method.
- Added a negative guardrail mutation reproducing the exact failed-domain defect.
- Preserved live Channel counts, Integration Event ownership, transport/security logic,
  predecessor contracts, and all existing enterprise workflows unchanged.

## 19.0.2.0.0

- Rebuilt `fleetone_integration` #38 from the latest supplied active FleetOne composite.
- Excluded all digit-prefixed basenames as user-declared backups.
- Preserved the exact Tracker Unit 10-key external Integration payload contract.
- Preserved the five original Tracker Rate external fields and external-rate payload method.
- Retained historical ACL XML ID `access_fleetone_integration_fleetone_integration`.
- Replaced tutorial scaffold with governed Provider, Channel, Mapping, Event/Attempt,
  Telemetry Device/Message, Sync Profile/Run and four operational wizards.
- Added fixed cross-domain outbound adapter catalog covering completed FleetOne owners through #37.
- Added API Key/HMAC inbound authentication, idempotency, rate/body limits, redaction,
  immutable evidence, retries and dead-letter handling.
- Added exact-host HTTPS outbound transport with redirects disabled.
- Added owner-safe Meter API ingestion and Fuel Pump → active Tank/Pump → Draft Fuel Ticket ingestion.
- Added PO/Receipt acknowledgement metadata, Tracker Rate sync evidence and source smart navigation.
- Added professional Search/List/Form, statusbars, action/smart/body/O2M buttons, analytical views,
  multi-company security, QWeb evidence reports and real Settings consumers.
- Replaced legacy `_sql_constraints` patterns with Odoo 19 `models.Constraint` only.
- Added Enterprise Development Guardrail Hard Gates 0–15, deterministic validators and prepared tests.
