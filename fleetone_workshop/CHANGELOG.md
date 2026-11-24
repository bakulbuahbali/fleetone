# Changelog

## 19.0.2.0.3 — 2026-10-12 — Runtime Cleanliness R1

Odoo 19 normalized search operators; canonical compute dependency; release validation metadata; release version; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.2.0.2 — Runtime Repair Cycle 2

- Fixed Odoo 19 Windows view validation failure in `views/workshop_order_views.xml`.
- Root cause: search filter `Overdue` referenced non-stored computed Boolean `fleetone.workshop.order.overdue` without a `search=` translator, so Odoo correctly rejected the field as unsearchable.
- Preserved `overdue` as a live non-stored computation because its truth changes with wall-clock time even when no record is written.
- Added `_search_overdue()` to translate `overdue = True/False` into stored `promised_date` + `state` domains.
- Added the hidden `overdue` field to the Workshop Order list so the existing `decoration-danger="overdue"` has an explicit loaded value.
- Added runtime regression coverage that executes the exact `[("overdue", "=", True)]` search domain.
- Added `ODOO19_COMPUTED_SEARCHABILITY_GATE` and audited every Workshop search-view filter domain for the same defect family.

## 19.0.2.0.1 — Runtime Repair Cycle 1

- Fixed Windows Odoo 19 activation failure while loading `data/workshop_qa_data.xml`.
- Root cause: custom Workshop role helpers treated the technical Odoo superuser like an ordinary user, so `fleetone.workshop.qa.item.create()` rejected trusted module seed records.
- Hardened `_has_group()` to accept only the server-side `env.su` superuser environment or the explicit Workshop role; ordinary user/backend authorization remains unchanged.
- Added a post-install regression test requiring all five default Workshop QA XML IDs.
- Added a deterministic `MODULE_DATA_SEED_SECURITY_GATE` to prevent this install-time defect from returning.

## 19.0.2.0.0


- Rebuilt `fleetone_workshop` as the named owner of internal workshop execution/capacity.
- Reused `fleetone_repair` as the sole Repair Order/job/labor/part authority.
- Added Site/Bay/Shift/Skill/Team masters, Workshop Order, assignments, technician time, part request staging, estimate revisions, QA and immutable events.
- Restored the deferred FleetOne `maintenance.equipment` / `maintenance.request` compatibility contract.
- Added advanced Odoo 19 forms, statusbars, smart buttons, body actions, One2many row actions, Kanban/Calendar/Pivot/Graph, reports, security, tests and deterministic source validation.
- Converted all constraints in this addon to Odoo 19 `models.Constraint` or Python `@api.constrains`; no legacy `_sql_constraints` remains.
- Excluded every source file whose basename begins with a digit from the implementation baseline/package.

- Hardened Workshop Part Request to read location-specific average cost from `fleetone.inventory.master` instead of assuming a cost field on `fleetone.part`.
- Enforced Inventory-enabled/company-compatible Workshop part source locations.
- Corrected technician skill validation and multi-unit Bay capacity semantics.
- Preserved the historical Workshop ACL XML ID on the real Workshop Order model with hardened permissions.
- Added explicit Workshop feature-preservation matrix.
