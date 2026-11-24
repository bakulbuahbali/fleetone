



# FleetOne Trip — Security Matrix

| Role | Trip | Operations | Config | Event evidence | Lifecycle authority |
|---|---|---|---|---|---|
| Viewer | Read | Read | Read | Read | None |
| User | Create/edit governed work | Stops/manifest/inspection draft | Read | Read | Plan/Start/Complete |
| Auditor | Read | Read | Read | Read immutable | None |
| Manager | Managed CRUD | Expense approval/rejection, cancellation | Manage | Read immutable | Governed manager actions |
| Administrator | Manager + FleetOne Admin | same | same | same | same |

Cross-owner rules: Trip cannot mutate Assignment/Driver period/Tracker/Fuel/Meter
using elevated rights. Tickler creation is allowed only if the operator also has
Tickler User authority. Internal `sudo()` is confined to immutable Trip Event
creation after the Trip workflow has authorized the operation.




