# FleetOne Tool — Security Matrix

| Role | Tool Kits | Assignment header | Custody lines | Immutable events | Missing/Lost authority |
|---|---|---|---|---|---|
| Viewer | Read | Read | Read | Read | None |
| User | Read | Create/edit Draft; Issue/Return | Create/edit Draft; Return | Read | None |
| Auditor | Read | Read | Read | Read | None |
| Manager | Manage | Govern lifecycle/setup | Govern lifecycle | Read | Yes |
| Administrator | Manager + FleetOne admin | same | same | same | same |

Backend methods remain authoritative. State/evidence fields are protected from ordinary writes. #31 delegates serialized Tool lifecycle changes to #30 and does not create a parallel security bypass.
