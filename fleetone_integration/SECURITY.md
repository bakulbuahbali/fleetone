# FleetOne Integration Security

## Roles

- **Integration Viewer** — read Integration configuration and evidence in allowed companies.
- **Integration Operator** — process/retry events, pair devices, run profiles and publish source records.
- **Integration Auditor** — read immutable transport, telemetry and run evidence.
- **Integration Manager** — configure Providers, Channels, mappings, profiles, credentials and retirement actions.
- **Integration Administrator** — Integration Manager plus FleetOne Administrator scope.

## Hard backend rules

UI visibility is not authorization. Model methods enforce role checks. Integration Event,
Attempt, Telemetry Message and Sync Run evidence cannot be forged through normal RPC/import.
A module-private non-serializable context token is used only by the bounded Integration
engine. Source drill-down is deliberately non-sudo.

The Channel **Run As User** is the security principal for owner-model reads/writes. The
private Integration context may authorize only Integration-owned extension metadata; it
does not bypass the Run As User's owner ACLs and record rules.

## Inbound

- active inbound Channels require API Key or HMAC-SHA256;
- HMAC includes timestamp skew validation and constant-time signature comparison;
- authentication occurs before Event creation;
- per-Channel rate limit and configured payload-size limit are enforced;
- idempotency is per Channel;
- credential-like JSON/header keys are redacted from durable evidence;
- external input selects only fixed inbound adapters/mapping keys.

## Outbound

- Active outbound Channel + Run As User are mandatory;
- HTTPS is default; HTTP is a deliberate development-only setting;
- exact Allowed Host is mandatory;
- redirects are rejected so host allow-listing cannot be bypassed;
- API Key/HMAC secrets are applied only in transport headers and never copied into Event evidence;
- source payloads are fixed allow-lists or exact preserved bridge payloads.

## Owner boundaries

Integration does not directly write posted Meter/Fuel/Fluid or immutable analytical evidence.
Meter readings use the Meter public service. Fuel Pump ingestion creates Draft Fuel-owned
tickets against active managed Tanks/Pumps. GPS evidence does not mutate Tracker transfers.
Reporting/Dashboard publication is read/publish only.
