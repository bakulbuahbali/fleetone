## 19.0.2.3.0 — 13 Oktober 2026

Assembly memakai fleetone.assembly.code. Relasi kategori lama dipertahankan terpisah. Current Unit ID mengikuti Unit; Unit ID at Event tetap snapshot. Detail biaya dan actual downtime disalin dari Repair.

Static-only release verification; Odoo registry, upgrade, migrations and Windows workflows require runtime UAT.

# Changelog

## 19.0.2.0.4 — 2026-10-12 — Runtime Cleanliness R1

release validation metadata; release version; unique field labels; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.2.0.3

- Fixed the real Windows Odoo 19 activation failure:
  `Invalid view fleetone.maintenance.history.search definition`.
- Root cause was the legacy search-view wrapper
  `<group expand="0" string="Group By">`, which is not accepted by the
  Odoo 19 search-view architecture used by the target runtime.
- Normalized the Maintenance History Group By container to plain `<group>`
  while preserving every child filter and `group_by` context.
- Scanned every search view in this addon; no other search-view group carries
  legacy `expand`, `string`, or `name` attributes.
- Added an Odoo 19 static search-view grammar gate so this failure family is
  rejected before runtime.

## 19.0.2.0.2

- Fixed Windows Odoo validation failure caused by the auto-generated Many2many
  table name `fleet_vehicle_fleetone_maintenance_history_bulk_print_wizard_rel`
  exceeding PostgreSQL's 63-byte identifier limit.
- Added explicit short relation table `fo_mh_bulk_vehicle_rel` with explicit
  `wizard_id` and `vehicle_id` columns for the Bulk Print wizard Unit selector.
- Scanned all six Many2many declarations in this addon; the other five already
  use explicit short relation names.
- Added a static gate that calculates/checks explicit and auto-generated
  Many2many relation names against PostgreSQL's 63-byte identifier limit.
- Added a runtime regression assertion for the Bulk Print relation metadata.

## 19.0.2.0.1

- Fixed the Windows Odoo 19 registry activation failure:
  `TypeError: __bases__ assignment ... object layout differs`.
- Removed seven unsupported plain-Python-mixin + `models.Model` multiple-inheritance declarations.
- Kept the exact master-merge and Workshop synchronization behavior through module-level helpers.
- Renamed extension Python classes to addon-specific names to make ownership clearer without changing Odoo model identities.
- Added a static hard gate that rejects ORM classes mixing `models.Model` / `TransientModel` / `AbstractModel` with extra Python bases.

## 19.0.2.0.0

- Rebuilt the active scaffold as a complete Odoo 19 Community Maintenance History addon.
- Excluded every basename beginning with `0` from the corrected package.
- Implemented protected Repair/Workshop read-model synchronization.
- Added FleetWise-style Unit + Repair Code / Assembly / Cost Code review workflow.
- Added searchable Repair Code, Labor/Vendor, Part Usage, cost and downtime analysis.
- Added Unit, Repair Order, and Workshop Order smart-button integration.
- Added user saved filters, quick review, bulk print, QWeb summary/detail reports, and reconciliation cron.
- Added explicit Odoo 19 `models.Constraint` usage and no legacy `_sql_constraints`.
- Added source validator, runtime tests, UI/UX matrix, parity matrix, completeness matrix, and hard-gate guardrail.

