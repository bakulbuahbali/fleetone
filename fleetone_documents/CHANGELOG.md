
## 19.0.2.1.1 — 2026-10-12 — Runtime Cleanliness R1

related selection; release validation metadata; release version; tracking/mail.thread; unique field labels; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.

## 19.0.2.1.0 — FleetWise gap batch 01
- Added an explicit manager-controlled “Unlink (Keep File)” operation for document versions.
- The action removes only FleetOne document linkage and deliberately preserves the underlying `ir.attachment` binary, matching the benchmark lifecycle without introducing a dependency on Repair.
- Existing date, description, versioning, open/download and active-document current-version safeguards are preserved.

# Changelog

## 19.0.2.0.0

- Rebuilt `fleetone_documents` from the latest active FleetOne source, excluding every basename beginning with `0`.
- Preserved all ten original active model/extension identities and all active field/method contracts.
- Reclaimed `fleetone.driver.document.type` and `fleetone.driver.document` from the explicit Driver #7 handoff as read-only compatibility registers over the central document engine.
- Integrated the canonical Driver, Component Registry, Driver compliance evidence, Unit License/Vehicle License/Permit, Partner, and Stock Picking contracts without reverse dependencies.
- Kept `fleetone.vehicle.picture` under `fleetone_vehicle` ownership rather than creating a duplicate picture engine.
- Hardened document lifecycle, confidentiality, company isolation, reassignment, file-size policy, retention and deletion.
- Replaced the broken scaffold ACL with role-based FleetOne Documents security while preserving the original ACL XML ID.
- Completed enterprise form/list/search coverage, smart buttons, statusbar, body actions, and One2many row actions.
- Added Upload, Link Existing Attachments, and controlled Reassign wizards.
- Added expiry/status daily refresh and native Odoo activity scheduling.
- Added Enterprise Development Guardrail, preservation/model/UI/completeness matrices, source validator, and runtime test source.

