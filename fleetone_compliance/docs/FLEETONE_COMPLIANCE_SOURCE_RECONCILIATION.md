# FleetOne Compliance — Source Reconciliation

## Original active source

The latest supplied FleetOne composite showed `fleetone_compliance` as a largely
unimplemented tutorial scaffold. The meaningful active business contract was the
Tracker extension method `_prepare_compliance_bridge_payload()` with seven exact
payload keys, plus the historical ACL XML ID. A design-oriented folder inventory also
named the intended Compliance domains: Category, Requirement, Checklist, Task, Audit,
Audit Line, Violation/Finding, Incident, Policy, Certification, Settings, Vehicle and
HR Employee extensions, plus four operational wizards.

## Reconciliation decisions

- **KEEP EXACT** — Tracker bridge method and seven-key payload.
- **KEEP** — historical ACL XML ID, repointed to a real Compliance Task ACL.
- **KEEP_AND_HARDEN** — every named Compliance business domain above.
- **KEEP_AND_COMPLETE** — HR Employee integration and per-Requirement Checklist → Audit
  Line expansion, both required to make the original structural intent operational.
- **ADD WITH GOVERNANCE** — immutable Compliance Events and governed-reason wizard to
  protect terminal/exception decisions from direct writes.
- **REUSE OWNER** — License, Driver qualification, Documents, PM, Repair, Recall,
  Traffic Violation, Contract and Insurance source records.
- **DEFER_WITH_CONTRACT** — generic alerting to #35 and analytics/integration/mobile/AI
  to their published later owners.
- **REJECT_WITH_REASON** — commented public tutorial controller/templates/demo and fake
  scaffold model; they contain no active business capability.
- **REWRITE** — any legacy `_sql_constraints` pattern to Odoo 19 `models.Constraint`.
- **REJECT** — every digit-prefixed basename as user-declared backup material.

The resulting addon is a governance/orchestration layer, not a second License,
Insurance, PM, Repair, Contract or Traffic Violation engine.

