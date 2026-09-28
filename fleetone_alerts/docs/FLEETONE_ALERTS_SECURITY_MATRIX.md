# FleetOne Alerts — Security Matrix

| Role | Rules/Channels/Subscriptions | Alert Event | Delivery/Execution/Digest | Lifecycle authority |
|---|---|---|---|---|
| Viewer | Read | Read | Read | None |
| Operator | Read | Read + governed ownership edits | Read; prepare digest through wizard | Run rules, notify, acknowledge, resolve |
| Auditor | Read | Read | Read immutable evidence | None |
| Manager | Manage | Read + governed ownership edits | Read | Operator actions + dismiss/reopen |
| Administrator | Manager + FleetOne Admin | same | same | same |

Lifecycle fields are protected by backend code, not button visibility. Event create is
internal-only; Delivery/Execution/Digest evidence cannot be freely edited or deleted.
Cross-domain source actions intentionally do not sudo. Company rules protect every
company-bound owned model and shared setup masters use `company_id=False` where intended.
Manual source execution is fixed-adapter + same-company only. Rule recipients/channels,
Event relational evidence, Delivery/Execution/Digest relationships and Tracker alert-bridge
opt-out are all validated again in backend model code so UI/RPC manipulation cannot bypass
the company or monitoring boundary.

