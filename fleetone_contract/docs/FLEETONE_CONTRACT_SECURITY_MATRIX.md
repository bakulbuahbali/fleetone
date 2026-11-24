
# FleetOne Contract — Security Matrix

| Role | Contract | Lines/Coverage | Setup | Events | Lifecycle |
|---|---|---|---|---|---|
| Viewer | Read | Read | Read | Read | None |
| User | Governed create/write | Governed create/write | Read | Read | No terminal authority |
| Auditor | Read | Read | Read | Read immutable | None |
| Manager | Managed CRUD | Managed CRUD | Manage | Read immutable | Activate/Hold/Resume/Expire/Renew/Close/Cancel |
| Administrator | Manager + FleetOne Admin | same | same | same | same |

