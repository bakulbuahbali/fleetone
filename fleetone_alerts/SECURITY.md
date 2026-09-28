# FleetOne Alerts Security

## Roles

- **Alerts Viewer** — read Alert Center, configuration and immutable evidence in allowed companies.
- **Alerts Operator** — run rules, acknowledge/resolve, notify, prepare digests.
- **Alerts Auditor** — read evidence; no lifecycle mutation authority.
- **Alerts Manager** — manage rules/channels/subscriptions and dismiss/reopen alerts.
- **Alerts Administrator** — Alerts Manager plus FleetOne Administrator scope.

## Backend boundary

Alert source identity, dedupe key, severity, timestamps, source snapshots and lifecycle
evidence are not writable through ordinary RPC/import. Event creation is restricted to
a module-private non-serializable context token. Delivery, Execution and Digest records
are evidence records and cannot be freely edited/deleted.

The rule engine uses `sudo()` only for bounded technical source reads and internal alert
evidence/delivery work. Source drill-down actions never sudo: normal source-model ACLs
and record rules still apply. Therefore seeing an Alert never grants access to the
underlying License, Contract, Insurance, Compliance, Repair or other source record.

## Multi-company

Company-bound Alert Event, Subscription, Delivery, Execution and Digest records are
restricted to allowed companies. Rule/Channel setup may be company-specific or shared.
Backend source adapters capture the source company. Manual source evaluation selects
only Rules from that same company. Rule constraints validate fallback recipients and
channels; Event constraints validate Rule, Unit, Driver, Tracker, Partner, Location and
recipient/owner company scope; Delivery, Execution and Digest evidence also revalidate
their company relationships.

The preserved Tracker `alerts_bridge_enabled` switch cannot be changed by an ordinary
Tracker write: disabling or re-enabling that monitoring bridge requires Alerts Manager
authority at the backend.

## Dynamic execution prohibition

No arbitrary `safe_eval`, Python expression, model name, textual domain or server-action
payload is accepted from Alert Rule configuration. Source type is a fixed selection and
maps to a fixed model/adapter in source code.

