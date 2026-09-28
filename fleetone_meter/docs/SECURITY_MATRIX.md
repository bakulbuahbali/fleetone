# FleetOne Meter — Security Matrix

| Capability | Viewer | User | Manager | Auditor | Admin | Backend enforcement |
|---|---:|---:|---:|---:|---:|---|
| Read Meter/Reading/Replacement/Rule | Yes | Yes | Yes | Yes | Yes | ACL + company rule |
| Create/edit Meter Master | No | No | Yes | No | Yes | ACL + `_require_meter_manager()` |
| Delete empty Meter | No | No | ACL no unlink | No | Yes | backend blocks if evidence exists |
| Create/edit Draft Reading | No | Yes | Yes | No | Yes | ACL + `_require_meter_user()` |
| Post Reading | No | Yes | Yes | No | Yes | method role + validation |
| Void Draft | No | Yes | Yes | No | Yes | method role |
| Void Posted | No | No | Yes | No | Yes | method escalates to Manager |
| Reset latest Posted to Draft | No | No | Yes | No | Yes | Manager + latest-only guard |
| Replace Meter | No | No | Yes | No | Yes | wizard ACL + backend Manager check |
| Manage Meter Rules | No | No | Yes | No | Yes | ACL + model backend Manager check |
| Recalculate | No | No | Yes | No | Yes | wizard ACL + backend Manager check |
| Close Gap | No | Yes | Yes | No | Yes | wizard ACL + normal post validation |
| Tracker->Meter creation | No | Yes* | Yes* | No | Yes* | Meter role + Tracker access + company/unit validation |
| Read audit evidence | Base role | Base role | Base role | Yes | Yes | implied FleetOne audit/admin roles |

`*` Tracker actions additionally require the appropriate `fleetone_tracker` group/ACL; Meter UI does not override Tracker security.

## Security invariants

- UI `groups`, invisibility, and readonly are usability aids, not authorization.
- Posted/Void Meter Reading business values are immutable through ordinary RPC/import.
- Replacement evidence cannot be edited or deleted after creation.
- Client context cannot forge the in-process object tokens used for controlled internal writes.
- Narrow bootstrap/native synchronization elevation occurs only inside already-authorized owner logic.

