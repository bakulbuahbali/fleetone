# FleetOne Compliance — Security Matrix

| Role | Setup | Tasks | Audits / Lines | Findings / Incidents | Policies / Certificates | Events | Lifecycle authority |
|---|---|---|---|---|---|---|---|
| Viewer | Read | Read | Read | Read | Read | Read | None |
| Officer | Read | Governed create/edit | Read | Create/edit governed | Read | Read | Task operational actions; Finding/Incident operational actions |
| Auditor | Read | Read | Create/edit Audit evidence | Read | Read | Read | Plan/start/result/complete Audit |
| Manager | Manage | Manage | Manage | Manage | Manage | Read immutable | Waive/close/cancel, policy/certificate authority |
| Administrator | Manager + FleetOne Admin scope | same | same | same | same | same | same |

Record rules restrict company-bound records to allowed companies. Shared setup masters
use `company_id=False`. Backend constraints independently validate target/source company
consistency so UI domains cannot be used as an authorization boundary.

Protected lifecycle/evidence fields are changed only through named methods with role
checks. Immutable Events reject ordinary create/write/unlink. Audit result fields are
changed only through row actions. A Checklist Item that requires an attachment rejects
a substantive result until evidence is attached.

