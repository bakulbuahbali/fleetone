
# FleetOne Mobile — Enterprise Completeness Matrix

| Capability | Source result | Runtime status |
|---|---|---|
| Addon #39 identity / #1–#38 dependency direction | PASS | Pending install |
| Original Tracker Unit Mobile bridge | 8/8 exact keys | Pending runtime |
| Historical ACL XML ID | PASS | Pending security load |
| Digit-prefixed backup exclusion | PASS | n/a |
| Trusted Device pair/suspend/resume/revoke | PASS | Pending runtime |
| Same-origin/custom-header pairing guard | PASS | Pending HTTP runtime |
| Hash-only HMAC access/refresh Session | PASS | Pending runtime |
| Absolute refresh expiry + rotation/revocation | PASS | Pending runtime |
| PWA token storage uses `sessionStorage` | PASS | Pending browser smoke |
| Fixed owner-safe Mobile dispatcher | 13/13 operations | Pending workflow smoke |
| Arbitrary model/method/eval dispatch | FORBIDDEN/PASS | Pending penetration review |
| Idempotent Sync + retry/dead-letter | PASS | Pending runtime |
| Trip Inspection exact `pretrip/posttrip` + `comment` owner contract | PASS | Pending Trip smoke |
| Workshop owner action handoff | PASS | Pending role tests |
| Meter owner service with `source="api"` provenance | PASS | Pending Meter smoke |
| Fuel Draft owner handoff + Driver→Employee bridge; no `pump_import` | PASS | Pending Fuel smoke |
| Alert owner acknowledge/resolve handoff | PASS | Pending Alerts role tests |
| Mobile Inbox evidence | PASS | Pending runtime |
| Media write-access/checksum evidence | PASS | Pending upload tests |
| GPS/heartbeat evidence without Tracker mutation | PASS | Pending runtime |
| PWA shell + service worker + workspace bootstrap | PASS | Pending browser/runtime |
| Six Search/List/Form sets | 6/6 PASS | Pending view compilation |
| Search-domain searchability | PASS | Pending view compilation |
| Device Kanban + Sync/GPS Pivot/Graph | PASS | Pending view compilation |
| Statusbar/action/smart/body/O2M buttons | PASS | Pending UI smoke |
| Multi-company + own-user backend security | PASS | Pending role matrix |
| Sensitive session/device hashes field-group restricted | PASS | Pending field-access smoke |
| Odoo 19 `models.Constraint`; no `_sql_constraints` | PASS | Pending DB schema load |
| PostgreSQL/ORM naming safety | PASS | Pending DB schema load |
| Device Security + Sync Evidence QWeb reports | PASS | Pending render |
| Latest predecessor contract validation | 73 assertions PASS | n/a |
| Negative mutation guardrail | 34/34 PASS | n/a |
| Prepared Odoo tests | 46 methods | **NOT EXECUTED here** |
| Windows fresh install / upgrade | Source ready | **NOT VALIDATED** |

Source/static PASS is intentionally not equivalent to Odoo runtime, production or move-ready acceptance.


Runtime repair 19.0.2.0.1: PWA static-resource lookup uses Odoo 19 `odoo.tools.file_open`; removed `get_module_resource` is validator-forbidden. Windows activation must still be rerun before runtime PASS is claimed.

