# FleetOne Insurance — Odoo 19 Community

`fleetone_insurance` is addon **#33** in the FleetOne standalone development order. It owns vehicle insurance policy, coverage, premium schedule, endorsement, claim and settlement-evidence workflows while reusing canonical Unit, Driver, Partner, Document, Purchase, Repair, Assignment, Trip, Tracker and Contract identities from predecessor addons.

## Enterprise scope

- governed Policy lifecycle: **Draft → Active ↔ Suspended → Expired / Closed / Cancelled**;
- time-bounded Unit coverage, Primary Policy selection and synchronization to the Vehicle-owned insurance summary;
- reusable Coverage master plus policy-specific limits, deductibles and effective periods;
- premium/installment schedule with operational payment evidence but no accounting posting engine;
- controlled Endorsements for Unit, Coverage, insured-value and period changes;
- Claim lifecycle: **Draft → Submitted → Survey → Approved / Rejected → Paid → Closed**;
- claim incident, repair, Driver, Assignment, Trip, Tracker/location and Contract provenance;
- claim cost evidence, immutable insurance audit events and Document/Purchase links;
- renewal and quick-claim/endorsement wizards, expiry activities/cron and QWeb Policy/Claim reports;
- professional Search/List/Form/Kanban/Calendar/Pivot/Graph UX where the business model justifies it;
- Viewer/User/Claims Adjuster/Auditor/Manager/Administrator roles, multi-company rules and backend authorization.

## Ownership boundary

`fleet.vehicle` remains the sole Unit master. `res.partner` remains insurer/broker/contact identity. `fleetone.document` remains document lifecycle authority. `purchase.order` remains purchasing authority. `fleetone.repair.order` remains Repair authority. `fleetone.contract` remains Contract authority. Insurance stores references and insurance-specific evidence; it does not clone those engines.

The active Tracker bridge `_prepare_insurance_bridge_payload()` is preserved with its original six keys. The historical ACL XML ID `access_fleetone_insurance_fleetone_insurance` is preserved and repointed to the real Policy User ACL.

## FleetWise direction

FleetWise Documentation Version 6 is the functional blueprint. FleetOne adapts its vehicle insurance intent to Odoo relational identities, protected workflow, multi-company records, immutable evidence and native activities/reports rather than copying legacy key-cascade behavior.

## Validation boundary

This package is source/static validated only. It does **not** claim Windows Odoo install, upgrade, registry, database, report-rendering or permission-runtime PASS until the user executes those gates in the real Odoo 19 environment.

