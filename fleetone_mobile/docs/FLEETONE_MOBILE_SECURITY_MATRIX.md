
# FleetOne Mobile — Security Matrix

| Role | Own evidence | Company evidence | Device config | Lifecycle/queue actions |
|---|---|---|---|---|
| Mobile User | Read own | No | No | API only, still subject to predecessor roles |
| Mobile Supervisor | Read | Read allowed companies | Read | Sync process/retry/dead-letter, Inbox delivered/cancel, test message |
| Mobile Auditor | Read via company scope | Read allowed companies | Read | None |
| Mobile Manager | Read | Read allowed companies | Create/edit Device | Pair, suspend/resume/revoke + Supervisor actions |
| Mobile Administrator | Manager | Manager | Manager | Manager + FleetOne admin scope |

The Mobile role hierarchy deliberately does not imply Trip, Assignment, Workshop, Meter,
Fuel or Alerts operator groups. Mobile requests re-enter owner models as the paired User.
Persistent raw access tokens, refresh tokens and pairing codes are forbidden.

