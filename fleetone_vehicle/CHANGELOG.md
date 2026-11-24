


# 19.0.2.3.0 — 29 Oktober 2026

FO-001: foto utama unit individual dan jalur New foto melalui form lengkap.

Validasi paket terbaru ada pada validation/STATIC_VALIDATION.json di root ZIP. Runtime Odoo belum dijalankan di lingkungan penyusunan.



## 19.0.2.2.1 — 2026-10-12 — Runtime Cleanliness R1

explicit multi-inherit model name; release version; view accessibility/xpath.

Consolidated source correction. Database, browser UI and business UAT acceptance remain pending on the target Windows instance. See the suite README_UPGRADE_ID.md and VALIDATION_REPORT_ID.md.

## 19.0.2.2.0 — FleetWise gap batch 01
- Added the new Standard/Extended Unit warranty and UDF 7–9 fields to the controlled Unit Master security surface.
- Added a stable post-renumber owner hook so downstream immutable projections can synchronize current Unit ID without Vehicle writing into their tables.
- Preserved the existing audited Change Unit ID wizard and all internal relations.

# Changelog

## 19.0.2.1.1
- Runtime-proven Odoo 19 upgrade correction for `fleetone_vehicle`.
- Removed the leading blank row before `security/ir.model.access.csv`, so Odoo reads the canonical `id,...` header in init/upgrade mode.
- Removed BOM/blank prefixes before XML declarations across the full active addon, including `security/fleetone_vehicle_rules.xml`.
- Re-audited every Python/XML/CSV manifest asset as one runtime contract instead of patching the first traceback only.
- Preserved FleetWise Model Code parity: canonical `fleet.vehicle.model` remains reused and MPG/GPH validation defaults remain intact.
- Windows Odoo runtime acceptance remains pending until this exact package upgrades successfully.


# Changelog

## 19.0.2.1.0
- Extended canonical `fleet.vehicle.model` with MPG/GPH defaults and Unit-level GPH overrides/apply-default action.



# Changelog

## 19.0.2.0.0

- Rebuilt `fleetone_vehicle` directly from the current original active FleetOne export under standalone FleetOne architecture.
- Excluded all backup/history files whose basename begins with a digit.
- Kept `fleet.vehicle` as the single canonical Unit master and reconciled the original parallel `fleetone.vehicle.master` design through the Master Model Registry.
- Removed later-addon engines from executable scope and assigned every one to a named future owner without silent feature loss.
- Added controlled lifecycle actions, audited Change Unit ID, Condition Code master, partner/vendor context, picture gallery, attachment/cost/audit smart buttons, and professional list/form/search UX.
- Added a neutral native Odoo Fleet make/model fallback so FleetOne can preserve FleetWise Unit-ID-only business creation semantics while remaining on canonical `fleet.vehicle`.
- Added backend authorization, multi-company rules, Odoo tests, guardrail documents, and a deterministic static validator.
- Hardened managed Unit history: direct unlink is blocked, archive requires terminal lifecycle, company reassignment is blocked, and key native Unit Master fields become FleetOne Manager-controlled after Unit ID assignment.
- Legacy `_sql_constraints` are absent; Odoo 19 `models.Constraint` is used where this addon owns SQL invariants.





