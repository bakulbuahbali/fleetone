# FleetOne Integration — Webhook/API Contract

Inbound route: `POST /fleetone/integration/webhook/<webhook_key>`.

Authentication is configured per Channel:

- API Key: exact value in the configured header (default `X-API-Key`), or
- HMAC-SHA256: `X-FleetOne-Timestamp` plus `X-FleetOne-Signature`, where signature is
  HMAC-SHA256 over `timestamp + "." + raw_body` using the Channel secret.

Optional `X-Event-Id` is the preferred idempotency identity. Without it, the SHA-256 of
the raw body becomes the idempotency key. Body must be one JSON object and respect the
configured maximum payload size.

Fixed inbound adapters: generic webhook, GPS telemetry, Meter reading, Fuel Ticket pump
import, Purchase acknowledgement and Receipt acknowledgement. Field Mapping may rename or
apply only fixed simple transforms; nested/dotted keys and executable expressions are not supported.
