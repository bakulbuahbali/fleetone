

## 19.0.2.1.2 — 2026-10-12 — Runtime Cleanliness R2

Effective label and unsupported tracking parameter corrections. R1 business changes preserved. Source checks strengthened to include False-valued parameters and related metadata. Target Windows runtime/UI validation pending.

## 19.0.2.1.1 — 2026-10-12 — Runtime Cleanliness R1

Odoo 19 normalized search operators; release validation metadata; release version; unique field labels; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.

## 19.0.2.1.0 — FleetWise gap batch 01
- Added independent Standard and Extended Unit warranty limits by date, odometer, and hour meter while preserving legacy warranty data.
- Added deterministic Unit warranty evaluation for downstream Repair snapshots.
- Expanded Unit User Defined Fields and company labels from six to nine and exposed company-specific labels on the Unit form.
- Added validation for new warranty ranges and limits.
- Added upgrade migration from legacy Unit warranty dates/notes into the initial Standard coverage tier without deleting legacy evidence.
- Removed a redundant unmanifested duplicate navigation XML artifact and corrected the source validator regex so the shipped addon validates deterministically.

## 19.0.2.0.3 — Upgrade-Safe Foundation

- Removed the whole-stack navigation reconciler from the module data load path.
- Base upgrade no longer performs broad `ir.ui.menu` writes across installed FleetOne addons.
- Canonical nine Home Menu roots remain defined in `fleetone_menus.xml`; downstream addon menu ownership must be corrected explicitly in their own source.
- This release does not and cannot clear a pre-existing Odoo module-operation lock in the database; that is runtime state and must be cleared before any upgrade attempt.

## 19.0.2.0.2 — Home Menu Navigation Contract Correction

- Corrected FleetOne navigation architecture: nine business domains are top-level Odoo Home Menu applications.
- Removed the visible single `FleetOne` wrapper from the runtime hierarchy; legacy XMLID remains inactive for backward compatibility.
- Reconciliation now reparents already-installed FleetOne addon menus directly to the appropriate domain root.
- No individual FleetOne addon upgrade is required solely to obtain the corrected navigation hierarchy.
- Added idempotent acceptance tests for nine top-level roots and legacy wrapper deactivation.


## 19.0.2.0.1 — Whole-Stack Runtime Navigation Reconciliation

- Executes the deterministic FleetOne navigation reconciler from the canonical navigation XML during module install/upgrade.
- Reconciles all currently installed FleetOne addon menus from the existing `ir.model.data` XMLIDs; individual addon upgrades are not required just to obtain the canonical menu hierarchy.
- Fixes legacy-container deactivation so `Configuration` and `Master Data` cannot remain visible after reconciliation.
- Preserves idempotency and cycle-safety of the navigation contract.
# Changelog

## 19.0.2.0.0

- Rebuilt from the original active FleetOne Base source for standalone Odoo 19 use.
- Excluded every basename beginning with `0`.
- Replaced legacy SQL constraints with Odoo 19 `models.Constraint`.
- Completed enterprise form/list/search coverage for Base masters.
- Added controlled master Replace & Delete workflow and hardened Global Wizard.
- Added Highway Tax monthly proration action, smart button, and schedule.
- Added Unit Master Odoo 19 integrity hardening and professional inherited UI.
- Reworked Base security into explicit Viewer/User/Manager/Audit Manager/Admin roles.
- Added source validator, enterprise evidence documents, and meaningful Odoo tests.
