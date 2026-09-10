# FleetOne Integration — Source Reconciliation

The latest supplied composite was treated as authoritative. Every basename beginning with
a digit was excluded before preservation decisions. The active Integration folder then
contains 14 files and is primarily tutorial scaffold.

Business-bearing source found:

- Tracker Unit external payload bridge (10 keys);
- Tracker Rate external-sync fields and payload bridge;
- historical Integration ACL external ID;
- addon summary intent for telematics, EDI, Fuel Pump, webhooks and cross-module bridges.

Decisions:

- **KEEP EXACT** — the two Tracker bridge contracts and public keys/fields.
- **KEEP** — historical ACL XML ID.
- **KEEP_AND_IMPLEMENT** — stated transport/integration intent as real governed models/services.
- **REUSE_OWNER** — all predecessor business data/workflows.
- **REJECT_WITH_REASON** — commented tutorial fake model/routes/templates/demo.
- **REJECT** — digit-prefixed backups.
- **REWRITE** — any legacy SQL constraint pattern to Odoo 19 `models.Constraint`.
- **DEFER_WITH_CONTRACT** — Mobile #39 and AI Predictive #40.

## Odoo 19 runtime repair 2026-08-26

Runtime registry validation proved that the Channel Search View could not domain-filter on
`failed_event_count` because that field is intentionally computed and non-stored with no
custom search method. The filter now uses `event_ids.state in ('failed', 'dead_letter')`,
which is business-equivalent, searchable through the Integration Event owner relation, and
keeps all Channel count fields live/non-stored. The static validator and negative guardrail
now fail closed on recurrence of this defect family.
