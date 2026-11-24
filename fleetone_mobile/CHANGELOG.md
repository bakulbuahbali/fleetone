
# Changelog

## 19.0.2.0.2 — 2026-10-12 — Runtime Cleanliness R1

release validation metadata; release version; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.2.0.1

- Runtime repair for Odoo 19.0.20251214 module-load `ImportError` in `controllers/pwa.py`.
- Replaced removed `odoo.modules.module.get_module_resource` with Odoo 19 `odoo.tools.file_open`.
- Preserved PWA service-worker and web-manifest routes, response headers, and Mobile business/security behavior.
- Audited the complete Mobile addon for the same legacy resource API family; no second occurrence remains.
- Hardened deterministic source validation and negative mutation testing so `get_module_resource` fails closed.
- Revalidated against authoritative latest composite `fleetone(20260827-215831).md`; no predecessor ownership/dependency changes.

## 19.0.2.0.0

- Direct Full Corrected rebuild of `fleetone_mobile` #39 from `fleetone(20260827-134412).md`.
- Excluded every digit-prefixed backup basename and removed the inactive tutorial scaffold.
- Preserved the active Tracker Unit Mobile bridge method and all eight payload keys exactly.
- Preserved the historical Mobile ACL XML ID and repointed it to a real Mobile-owned model.
- Added trusted Device, revocable Session, Offline Sync, Mobile Inbox, Media and GPS/Heartbeat evidence owners.
- Added HMAC-SHA256 signed access/refresh tokens using Python standard library only; raw tokens are never persisted.
- Added assigned-user, one-time, expiring Device pairing with same-origin/custom-header protection and Device UUID hash evidence.
- Added absolute refresh-session expiry, refresh rotation and Device suspend/revoke session invalidation.
- Added fixed 13-operation owner-safe field dispatcher for Assignment, Trip/Inspection, Workshop, Meter, Fuel Draft and Alert triage.
- Reconciled exact Trip owner contract: inspection values `pretrip/posttrip`, owner field `comment`, and template-line aware inspection updates.
- Reconciled Fuel owner contract by mapping `fleetone.driver.employee_id` to Fuel's `hr.employee` driver field and forbidding Mobile `pump_import` ownership.
- Kept Meter provenance owner-safe through `create_reading_from_source(..., source="api", reference="MOBILE:<idempotency>")`.
- Added idempotent offline sync, retry/dead-letter evidence and Supervisor backend guards on manual queue actions.
- Added Mobile Inbox lifecycle evidence, immutable Media checksum/source evidence, and GPS/heartbeat evidence without Tracker lifecycle mutation.
- Added same-user bearer authorization that re-enters Odoo as the paired real user; Mobile roles do not imply predecessor domain roles.
- Added PWA shell, service worker, session-scoped browser token storage, Device pairing, workspace bootstrap and Inbox UI.
- Added professional Search/List/Form coverage for all six persistent owner models, Device Kanban, Sync/GPS analysis, statusbars, smart/body/O2M buttons and predecessor Mobile evidence navigation.
- Added Device Security Brief and Mobile Sync Evidence QWeb reports.
- Added Enterprise Development Guardrail Hard Gates 0–15, structural/preservation/UI/security/parity/completeness documentation, API/architecture/policy references, deterministic validators and prepared Odoo tests.
- Final source gates include 73 latest-predecessor assertions and 34 negative mutation failure classes.

