# FleetOne Violation — Security Matrix

| Role | Cases/details | Appeals | Settlements | Point/Event evidence | Setup | Lifecycle |
|---|---|---|---|---|---|---|
| Viewer | Read | Read | Read | Read | Read | None |
| User | Create/edit Draft/Review | Submit/withdraw | Read | Read | Read | Submit Review / Appeal |
| Officer | Governed update | Review/decide | Create/Post | Read | Read | Confirm, settle, Paid, Close |
| Auditor | Read | Read | Read | Read immutable | Read | None |
| Manager | Managed | Managed | Managed Draft | Read immutable | Manage | Reset, Cancel, Reassign, critical approval |
| Administrator | Manager + FleetOne Admin | same | same | same | same | same |

Backend guards are authoritative. Point ledger and audit events are internal-token-only create and non-deletable. Posted settlement rows cannot be edited/cancelled. After confirmation, Driver/Unit identity is evidence and cannot be rewritten through the reassign wizard. Sanction recommendations do not mutate Driver lifecycle.
