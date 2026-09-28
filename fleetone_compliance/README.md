# FleetOne Compliance — Odoo 19 Community

`fleetone_compliance` is FleetOne addon **#34**. It is the cross-domain governance
layer that turns regulatory, safety, maintenance, documentary, insurance and
contract evidence owned by predecessor addons into auditable Compliance Tasks,
Audits, Findings, Incidents, Policies/SOPs and Compliance Certificates.

## Business scope

The addon provides:

- reusable Compliance Categories, Requirements and per-requirement Checklist Items;
- governed Compliance Tasks for Company, Unit, Driver, HR Employee or Contract targets;
- owner-safe evidence evaluation from Vehicle License, Driver License/Certification,
  Documents, Insurance, PM, Repair, Recall, Traffic Violation and Contract domains;
- Compliance Audits with checklist expansion, row-level Pass / Observation / N/A /
  Fail actions, evidence attachments, score and controlled completion;
- Compliance Findings / non-conformities with investigation, corrective-action,
  verification, closure and waiver lifecycle;
- Compliance Incidents linked to Unit, Driver, Assignment, Trip and Repair provenance;
- versioned internal Policies/SOPs with approval, activation, supersede and retirement;
- auditable Compliance Certificates with issue, suspend, resume, revoke and expiry lifecycle;
- immutable Compliance Event evidence created only by controlled backend workflows;
- mass requirement assignment, audit scheduling, governed bulk actions, deterministic
  CSV requirement-template import and governed-reason wizards;
- professional Search/List/Form views for every browsable persistent model, plus
  Kanban/Calendar/Pivot/Graph where the business use justifies them;
- statusbars, header actions, smart buttons, body actions and real One2many row actions;
- Unit, Driver, HR Employee, Tracker, Contract, Insurance Policy and Repair Order navigation;
- daily due-task review and certificate-expiry processing using Compliance-owned activities;
- QWeb Compliance Audit and Compliance Certificate reports.

## Ownership boundary

Compliance orchestrates evidence; it does **not** steal source ownership. License
and Permit lifecycle remains in `fleetone_license`; Driver qualification remains in
`fleetone_license_cert`; digital documents remain in `fleetone_documents`; PM,
Repair, Recall, Traffic Violation, Contract and Insurance remain in their named
predecessor addons. Generic alert orchestration remains owned by later addon
`fleetone_alerts` #35, so Compliance never depends on #35 or later.

The original active Tracker bridge `_prepare_compliance_bridge_payload()` is
preserved with its exact seven published keys. The historical ACL XML ID
`access_fleetone_compliance_fleetone_compliance` is also preserved and now points
to the real Compliance Task ACL rather than a tutorial scaffold.

## Odoo 19 hardening

- legacy `_sql_constraints` is forbidden; database constraints use `models.Constraint`;
- explicit Many2many relation names are kept under PostgreSQL's 63-byte identifier limit;
- unsafe ORM multiple Python bases are rejected;
- Odoo 19 `<list>` and direct `readonly` / `invisible` expressions are used;
- Search View `<group>` containers are plain Odoo 19 groups;
- lifecycle/evidence fields are backend-protected from forged RPC/import writes;
- immutable events use a module-private non-serializable capability token;
- predecessor evidence reads are read-only and owner-safe;
- no public tutorial controller, fake demo architecture, arbitrary `eval`, or dynamic ACL engine ships.

Planning defaults in Settings are operational rather than decorative: Assign Requirements consumes the configured default due days, Schedule Audit consumes the configured planning days, and the daily Task review job obeys the Auto-evaluate switch.

## Runtime boundary

This package is source/static validated. The prepared Odoo post-install tests are
source artifacts and have **not** been executed inside the user's Windows Odoo 19
database from this environment. Fresh install, upgrade/idempotency, security,
workflow, cron and report-render runtime acceptance remain separate gates.

