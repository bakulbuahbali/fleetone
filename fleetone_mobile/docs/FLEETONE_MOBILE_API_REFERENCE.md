
# FleetOne Mobile — API Reference

All bearer endpoints use the paired real Odoo User. Mobile roles do not imply owner-domain roles.

| Endpoint | Auth | Purpose |
|---|---|---|
| `POST /fleetone/mobile/pair` | Odoo user session + same-origin pairing header | Consume one-time pairing code and issue tokens |
| `POST /fleetone/mobile/refresh` | refresh token | Rotate access/refresh secret without extending absolute Session refresh expiry |
| `GET /fleetone/mobile/bootstrap` | bearer | Compact authorized Assignment/Trip/Workshop/Alert workspace |
| `POST /fleetone/mobile/sync` | bearer | Idempotent batch of fixed owner operations |
| `GET /fleetone/mobile/inbox` | bearer | Fetch Mobile Inbox evidence |
| `POST /fleetone/mobile/inbox/read` | bearer | Mark own/device message read |
| `POST /fleetone/mobile/gps` | bearer | Write immutable Mobile GPS/heartbeat evidence |
| `POST /fleetone/mobile/media` | bearer | Upload immutable media evidence after source write-access check |
| `GET /fleetone/mobile/app` | Odoo user session | PWA shell |

## Sync operations

`assignment_start`, `assignment_hold`, `assignment_resume`, `trip_inspection_post`,
`trip_start`, `trip_complete`, `workshop_start`, `workshop_pause`, `workshop_complete`,
`meter_reading`, `fuel_draft`, `alert_acknowledge`, `alert_resolve`.

The client supplies an `idempotency_key` (maximum 128 characters) and a JSON object payload.
There is no client-selected model, method, Python expression or textual domain.

### Trip inspection

Use `inspection_type` = `pretrip` or `posttrip`, matching the Trip owner exactly. Mobile
updates owner-template lines by `line_id` or exact name when a template exists; it creates
custom lines only when the Trip owner produced no template lines.

### Fuel draft

`driver_id` means the FleetOne Driver identity. Mobile explicitly resolves
`fleetone.driver.employee_id` because Fuel owns an `hr.employee` field. `source_kind`
may be `manual` (managed Tank required) or `external_vendor` (Vendor required). Mobile
never creates `pump_import` evidence; that remains an Integration/Fuel owner concern.

