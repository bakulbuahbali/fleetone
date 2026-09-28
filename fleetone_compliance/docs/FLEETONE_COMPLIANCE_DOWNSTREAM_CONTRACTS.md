# FleetOne Compliance — Stable Downstream Contracts

Addon #34 may publish stable contracts to #35+ but never depend on those later addons.

## Stable identities

Downstream consumers should use:

- `fleetone.compliance.requirement` and `fleetone.compliance.checklist` for governance setup;
- `fleetone.compliance.task` for target-bound compliance status/evidence summaries;
- `fleetone.compliance.audit` / `fleetone.compliance.audit.line` for audit evidence;
- `fleetone.compliance.violation` as Compliance Finding/non-conformity (not Traffic Violation);
- `fleetone.compliance.incident` for compliance incident provenance;
- `fleetone.compliance.policy` for Policy/SOP lifecycle;
- `fleetone.compliance.certification` for formal Compliance Certificates;
- immutable `fleetone.compliance.event` for workflow evidence.

The exact Tracker bridge `_prepare_compliance_bridge_payload()` remains a stable seven-key
contract and must not be silently changed by later addons.

## Expected later consumers

- #35 Alerts may notify on Task attention/due state, open critical Findings, Incidents
  and Certificate expiry without owning their lifecycle.
- #36 Reporting may aggregate Tasks/Audits/Findings/Certificates.
- #37 Dashboard may display compliance score and backlog KPIs.
- #38 Integration may expose owner-approved API/webhook representations.
- #39 Mobile may expose bounded field workflows for officers/auditors.
- #40 AI Predictive may consume governance outcomes as features but must not auto-bypass
  Compliance authorization or immutable evidence.

