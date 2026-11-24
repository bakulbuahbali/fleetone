


# 19.0.2.5.0 — 29 Oktober 2026

FO-006/007/008: lifecycle filter, default driver, layar Gate dan role Gate Officer.

Validasi paket terbaru ada pada validation/STATIC_VALIDATION.json di root ZIP. Runtime Odoo belum dijalankan di lingkungan penyusunan.


## 19.0.2.3.0 — 13 Oktober 2026

Inspection dapat dibuat langsung untuk Unit tanpa Trip. Dimensi meter dipilih eksplisit dan posting melalui owner Meter sebelum inspection menjadi Posted; pengulangan tidak membuat evidence baru.

Static-only release verification; Odoo registry, upgrade, migrations and Windows workflows require runtime UAT.

# Changelog

## 19.0.2.0.1 — 2026-10-12 — Runtime Cleanliness R1

compute storage separation; release validation metadata; release version; unique field labels; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.


## 19.0.2.0.0

- Rebuilt FleetOne addon #27 from the latest active composite source.
- Excluded all basenames beginning with digit `0` as user-declared backups.
- Replaced the tutorial scaffold with an enterprise Trip domain while preserving
  the active Tracker bridge `_prepare_trip_bridge_payload` and historical ACL ID.
- Added route planning, stop execution, generic manifest, pre/post-trip
  inspections, bounded expenses, immutable events, tracker snapshots, Assignment
  provenance, meter/fuel navigation and operational KPI.
- Added controlled Draft → Planned → En Route → Completed / Cancelled lifecycle.
- Added professional Search/List/Form/Kanban/Calendar/Pivot/Graph UX, statusbar,
  smart/body/One2many actions and QWeb reports.
- Added company-aware security, owner-safe Tickler handoff, schedule review cron,
  Hard Gate 0–15 documentation and deterministic source validator.
- Legacy `_sql_constraints` is forbidden; Odoo 19 `models.Constraint` is used.




