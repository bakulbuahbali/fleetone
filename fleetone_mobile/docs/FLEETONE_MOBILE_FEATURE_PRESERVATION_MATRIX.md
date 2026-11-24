
# FleetOne Mobile — Feature Preservation Matrix

| Contract / baseline | Decision | Final treatment |
|---|---|---|
| Addon #39 Mobile owner | KEEP_AND_IMPLEMENT | Mobile/PWA boundary above #1–#38; no #40 dependency. |
| Tracker Unit `_prepare_mobile_bridge_payload()` | KEEP EXACT | Same method name and all 8 original keys. |
| Historical ACL XML ID | KEEP | Repointed to real Device read access; fake tutorial model removed. |
| Digit-prefixed files | REJECT | User-declared backups; validator-enforced exclusion. |
| Backup PyJWT/cryptography dependency | REJECT_WITH_REASON | Standard-library HMAC-SHA256 avoids new deployment dependency. |
| Device/session intent | KEEP_AND_HARDEN | Trusted Device + hash-only token evidence + revoke/expire. |
| Offline queue intent | KEEP_AND_HARDEN | Idempotency + fixed owner whitelist + retry/dead-letter. |
| Mobile field actions | REUSE OWNER | Assignment/Trip/Workshop/Meter/Fuel/Alert owner methods remain authoritative. |
| GPS evidence | ADD_WITH_BOUNDARY | Mobile-owned immutable evidence; no Tracker lifecycle mutation. |
| Media evidence | ADD_WITH_BOUNDARY | Size/checksum/source access validation; immutable metadata. |
| Push intent | ADAPT | Auditable Mobile Inbox; external push-provider transport is not fabricated. |
| AI Predictive | DEFER_WITH_CONTRACT | #40 may consume Mobile evidence; #39 never depends on #40. |

