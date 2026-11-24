
# FleetOne Mobile — Full Structural Inventory

## Original active source

After excluding every basename beginning with a digit, the latest active Mobile folder is
a small tutorial scaffold. Its meaningful executable business contract is
`fleetone.tracker.unit._prepare_mobile_bridge_payload()` with eight payload keys plus the
historical ACL external ID. The richer `00__manifest__.py` is a user-declared backup and
is not used as authoritative preservation evidence.

## Final persistent owners

1. `fleetone.mobile.device` — trusted-device identity, assignment and pairing lifecycle.
2. `fleetone.mobile.session` — hash-only, signed, revocable access/refresh session evidence.
3. `fleetone.mobile.sync` — idempotent offline operation queue and execution evidence.
4. `fleetone.mobile.push` — auditable Mobile Inbox/delivery/read evidence.
5. `fleetone.mobile.media` — immutable uploaded-media metadata/checksum/source evidence.
6. `fleetone.mobile.gps` — immutable GPS/heartbeat field evidence.

## Transient models

- `fleetone.mobile.device.pairing.wizard`
- `fleetone.mobile.push.test.wizard`

## Predecessor / standard extensions

- `fleetone.tracker.unit` — exact active 8-key Mobile bridge + Device/GPS navigation.
- `fleet.vehicle` — Device/GPS Mobile evidence navigation.
- `fleetone.driver` — Device/GPS evidence navigation and Fuel employee bridge use.
- `fleetone.assignment` — Mobile Sync evidence navigation only.
- `fleetone.trip` — Mobile Sync evidence navigation only.
- `fleetone.workshop.assignment` — Mobile Sync evidence navigation only.
- `fleetone.alert.event` — Mobile Sync/Inbox evidence navigation only.
- `res.config.settings` — token lifetime, pairing, retry and media controls.

## Fixed owner-safe operation whitelist — 13

1. Assignment Start
2. Assignment Hold
3. Assignment Resume
4. Trip Inspection Post
5. Trip Start
6. Trip Complete
7. Workshop Start
8. Workshop Pause
9. Workshop Complete
10. Meter Reading through `create_reading_from_source(..., source="api")`
11. Fuel Draft creation only
12. Alert Acknowledge
13. Alert Resolve

No arbitrary client-selected model, method, domain or Python expression is accepted.
Trip Inspection uses owner values `pretrip/posttrip` and field `comment`; Fuel Driver is
mapped from FleetOne Driver to its linked `hr.employee`; `pump_import` remains outside
Mobile ownership.

## Operational assets

The package contains five Mobile roles, ACLs and own-user/allowed-company record rules;
sequences, system parameters and crons; six Search/List/Form view sets; Device Kanban;
Sync/GPS Pivot/Graph; statusbars, action/smart/body/O2M buttons; two modal wizards;
predecessor smart navigation; Settings; Mobile menus; 11 HTTP/PWA routes; PWA shell,
service worker and browser-session token handling; two QWeb reports; static description;
three additional API/architecture/policy reference documents; deterministic source and
predecessor validators; a 35-class negative mutation guardrail; and 46 prepared Odoo test
methods.

Final static model/view evidence: **6 persistent owners, 2 transients, 8 extensions,
13 fixed operations, Search/List/Form 6/6, 95 XML IDs, 11 HTTP/PWA routes, 46 prepared
test methods, 73 predecessor assertions, 35 negative failure classes**. Exact package
file counts are recorded in `SOURCE_STATIC_VALIDATION.txt` after final evidence packaging.

