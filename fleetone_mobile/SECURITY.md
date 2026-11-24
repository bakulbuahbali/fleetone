
# FleetOne Mobile Security

## Identity and token boundary

- Device pairing is assigned-user + expiring one-time code + hashed physical Device UUID.
- Pairing requests require Mobile User authorization, a Mobile-specific custom header and same-origin Origin/Referer validation.
- Raw pairing codes exist only in a transient wizard; persistent Device records retain only hashes/evidence.
- Access/refresh tokens are HMAC-SHA256 signed and only SHA-256 token digests are persisted.
- Access/refresh/device hash fields are restricted to Mobile Manager at field level.
- Refresh rotates token evidence but never extends the absolute Session refresh expiry.
- Device suspend/revoke invalidates active Sessions.
- PWA bearer/refresh tokens use browser `sessionStorage`, not `localStorage`.

## Authorization boundary

- Bearer endpoints reconstruct the environment as the paired real Odoo User and selected company.
- Mobile roles never imply Assignment, Trip, Workshop, Meter, Fuel or Alerts operational roles.
- Source records remain subject to their owner ACLs, record rules and backend action guards.
- Offline Sync is a fixed 13-operation whitelist; arbitrary model names, method names, Python expressions, textual domains, `safe_eval` and dynamic method dispatch are forbidden.
- Manual Sync process/retry/dead-letter UI actions require Mobile Supervisor in backend code, not only button visibility.

## Evidence and multi-company boundary

- Sync, Session, Media and GPS evidence cannot be forged through ordinary create/write/import paths.
- Media source attachment requires normal user `write` access to the referenced source record.
- GPS is Mobile-owned evidence and does not mutate Tracker lifecycle/current-location ownership.
- Record rules isolate own-user evidence and allowed companies; Supervisor/Auditor/Manager visibility expands only within allowed companies.
- Fuel Draft maps FleetOne Driver to the linked Fuel `hr.employee`; unmapped drivers are rejected.
- Mobile refuses Fuel `pump_import`, preserving Integration/Fuel ownership.

