# FleetOne Alerts — Source Reconciliation

## Active original source

The latest supplied composite contains a small active `fleetone_alerts` scaffold after
excluding digit-prefixed basenames. The active manifest depends only on `base` and loads
tutorial views. Commented controller/template/demo/model files are non-functional. The
business-bearing source is the Tracker History alert-candidate bridge and Tracker Unit
payload bridge, plus the historical ACL ID. A richer digit-prefixed manifest exists in
the source export but is explicitly ignored under the user's backup rule and is not used
as preservation evidence.

## Decisions

- **KEEP EXACT** — both Tracker bridge method contracts and all original payload keys.
- **KEEP** — historical ACL external ID, repointed safely.
- **KEEP_AND_IMPLEMENT** — alert-rule, multi-channel, dedup/throttle, subscription,
  digest and execution-log intent stated by the active addon summary.
- **REUSE OWNER** — all predecessor operational/governance sources, including Compliance
  Certificate lifecycle owned by #34.
- **KEEP_AND_COMPLETE** — #34's published downstream contract that #35 Alerts may notify
  on Task attention, critical Findings, Incidents and Certificate expiry.
- **ADD WITH GOVERNANCE** — protected Alert lifecycle, immutable Delivery/Execution,
  persisted Digest and source smart navigation.
- **REJECT_WITH_REASON** — commented tutorial controller/templates/demo/fake model.
- **REJECT** — digit-prefixed backup basenames.
- **REWRITE** — any legacy `_sql_constraints` pattern to `models.Constraint`.
- **DEFER_WITH_CONTRACT** — Reporting/Dashboard/Integration/Mobile/AI to #36–#40.

