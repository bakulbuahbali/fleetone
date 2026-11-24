# FleetOne Dashboard — Downstream Contracts

Dashboard #37 may not depend on later addons. It publishes read-oriented presentation
contracts for later layers:

- #38 Integration may expose secured dashboard aggregates externally but must not mutate
  immutable Dashboard/Reporting evidence.
- #39 Mobile may open the same role-authorized dashboard action or use bounded aggregate
  methods; backend security remains authoritative.
- #40 AI Predictive may consume Reporting/immutable Dashboard trend evidence as features,
  but prediction ownership belongs to AI and it must not rewrite Dashboard history.

The original Tracker Unit and Tracker Rate Dashboard bridge APIs remain compatibility
contracts for downstream consumers.

