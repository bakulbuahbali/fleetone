
# FleetOne Mobile — Stable Downstream Contracts

Addon #39 never depends on #40. `fleetone_ai_predictive` may later consume stable,
read-only Mobile evidence such as Device trust state, Sync outcome/operation, GPS
heartbeat and Media metadata. AI must not mutate Session secrets, replay Sync operations,
or become Mobile Device lifecycle owner.

The original Tracker Unit 8-key Mobile bridge remains a compatibility API. Any #40 adapter
must consume it without redefining Tracker or Mobile ownership.

