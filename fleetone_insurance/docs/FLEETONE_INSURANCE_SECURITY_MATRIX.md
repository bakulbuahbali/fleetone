# FleetOne Insurance — Security Matrix

| Role | Policy | Claim | Setup | Evidence | Lifecycle authority |
|---|---|---|---|---|---|
| Viewer | Read | Read | Read | Read | None |
| User | governed Draft create/edit | create/update Draft/Submitted data | Read | Read | submit claim, operational wizards |
| Claims Adjuster | Read | assessment/approval evidence | Read | Read | Survey, Approve, Reject |
| Auditor | Read | Read | Read | Read immutable | None |
| Manager | governed manage | settlement manage | Manage | read immutable | Policy lifecycle, endorsement apply, mark paid/close |
| Administrator | Manager + FleetOne admin scope | same | same | same | same |

Backend method guards and multi-company record rules remain authoritative even if a caller forges RPC values or bypasses UI invisibility. `fleetone.insurance.claim.event` is immutable and internally created with a module-private object token.

