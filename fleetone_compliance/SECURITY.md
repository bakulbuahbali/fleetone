# FleetOne Compliance Security

UI visibility is never authorization. ACLs, multi-company record rules and backend
workflow guards are authoritative.

## Roles

- **Compliance Viewer** — read operational compliance, setup and immutable evidence.
- **Compliance Officer** — create/update governed Tasks, Findings and Incidents and
  perform allowed operational workflow actions.
- **Compliance Auditor** — plan/run Audits and record row-level audit results.
- **Compliance Manager** — manage configuration, approval/waiver/closure decisions,
  Policies and Certificates.
- **Compliance Administrator** — Compliance Manager plus FleetOne Administrator scope.

## Backend lifecycle boundary

Protected lifecycle fields cannot be changed by ordinary create/write RPC/import.
State changes are exposed through named business actions. Immutable
`fleetone.compliance.event` rows reject ordinary create, write and unlink.
Internal lifecycle/evidence creation uses a module-private `object()` token that a
serialized client cannot forge.

The only elevated operations are narrowly bounded internal evidence/event creation
and predecessor evidence reads after the local business target and company have
already been validated. `sudo()` is never used as a generic authorization bypass.

## Multi-company

Operational records are restricted to the current user's allowed companies.
Categories, Requirements and Checklist Items may be shared with `company_id=False`;
all target-bound Tasks, Audits, Findings, Incidents, Policies, Certificates and
Events are company-scoped. Backend constraints reject cross-company source/target
combinations even when a UI domain is bypassed.

## Delete and evidence policy

Terminal operational evidence is not destructively deleted. Draft/setup records
may be removed only under their explicit state/reference rules. Compliance Events
are immutable. Archived records remain available as governance history.

