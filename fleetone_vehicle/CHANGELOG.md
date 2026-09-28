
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

