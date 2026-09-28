# FleetOne Meter Security

FleetOne Meter treats meter readings and replacements as operational evidence.
Hiding a button does not authorize an operation.

## Roles

- **Meter Viewer** — read-only Meter Master, Readings, Replacements, and Rules.
- **Meter User** — record/edit Draft readings, post valid readings, void through controlled
  action, use Tracker meter bridge, and use Close Gap.
- **Meter Manager** — manage Meter Masters/Rules, reset the latest posted reading to Draft,
  replace/retire/reactivate meters, and run recalculation.
- **Meter Auditor** — read-only evidence role layered on FleetOne Audit Manager.
- **Meter Administrator** — Manager plus FleetOne Administrator.

## Backend controls

- Company record rules isolate Meter records to allowed companies.
- Meter identity (`vehicle_id`, `meter_type`) cannot be changed after readings/replacements exist.
- Direct meter lifecycle state mutation is blocked.
- Direct Reading state mutation is blocked.
- Posted/Void reading business values are immutable outside controlled workflow methods.
- Posted/void readings cannot be deleted.
- Replacement records are immutable evidence after creation.
- Tracker-to-Meter conversion checks Meter role and Unit/company consistency.
- Internal synchronization uses private Python object tokens, not client-spoofable context strings.
- Normal Unit summary synchronization reuses Vehicle's unforgeable internal-write API rather than bypassing Vehicle policy.
- Narrow `sudo()` is reserved for bootstrap/provisioning and internal migration-style synchronization after FleetOne owner logic has established the operation.

