# FleetOne Alerts — Stable Downstream Contracts

Addon #35 may expose stable Alert identities to later addons but may never depend on
#36+. Downstream consumers should read `fleetone.alert.event`, `.rule`, `.delivery`,
`.execution` and `.digest` evidence without mutating protected lifecycle/source fields.

- #36 Reporting may aggregate Alert state, severity, source type, age, due date,
  resolution and delivery evidence.
- #37 Dashboard may visualize Alert KPIs/triage counts using stable owned models.
- #38 Integration may publish controlled Alert events/webhooks without becoming the
  alert lifecycle owner.
- #39 Mobile may expose role-authorized triage/actions through the same backend methods.
- #40 AI Predictive may create/consume predictive-source alerts only through an explicit
  later adapter; #35 does not depend backward on AI.

The two Tracker bridge payload contracts preserved from the original source remain public
compatibility APIs. Later consumers must not redefine Tracker, source domain or Alert
ownership around them.

