# FleetOne Insurance — Stable Downstream Contracts

Addon #33 may be consumed by #34+ but never depends on them.

Stable owner models: `fleetone.insurance.policy`, `.coverage`, `.policy.coverage`, `.policy.vehicle`, `.premium`, `.endorsement`, `.claim`, `.claim.cost`, `.claim.event`.

Stable operational signals include Policy `state`, date range, renewal notice, Primary Unit Coverage, insured/premium totals, Claim `state`, severity/type, incident date, approved/paid/outstanding amounts, Repair/Driver/Assignment/Trip/Tracker/Contract provenance and immutable audit events.

`fleetone_compliance` #34 may evaluate current Policy/Unit compliance; #35 Alerts may consume expiry/open-claim signals; #36/#37 Reporting/Dashboard may aggregate; #38 Integration may export safe contracts; #39 Mobile may expose governed workflows; #40 AI may consume features. Later addons must not redefine Insurance ownership or mutate immutable evidence directly.

