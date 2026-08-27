# FleetOne Integration — Security Matrix

| Role | Configuration | Event operations | Evidence | Credentials |
|---|---|---|---|---|
| Viewer | Read | Read | Read | No |
| Operator | Read | Process/Retry/Publish/Pair/Run | Read | No |
| Auditor | Read | None | Read immutable evidence | No |
| Manager | Manage | Operator + Dead Letter/Cancel/Retire/Rotate | Read | Manage |
| Administrator | Manager + FleetOne Admin | same | same | same |

Backend guards are authoritative. Event/Attempt/Telemetry Message/Sync Run evidence cannot
be created or rewritten by ordinary RPC/import. Channel company/provider/run-as/mapping
relationships are checked in Python. Device Channel/Provider pairing is checked. Outbound
Sync Profile Channel/Mapping/source relationships are checked.

Public ingress authenticates first, then applies rate/body limits, idempotency and redaction.
Outbound transport requires exact host and disables redirects. Source business work executes
as a normal Run As User. Non-sudo drill-down keeps owner ACLs/rules intact.
