
# Changelog

## 19.0.2.0.1

- Runtime compatibility repair for Odoo 19 search views.
- Removed deprecated attributes from every `<group>` nested inside a `<search>` view while preserving all filters and Group By behavior.
- Corrected the blocker reported at `views/component_registry_views.xml` during real Windows Odoo module loading.
- Expanded the deterministic validator with an `ODOO19_SEARCH_VIEW_GATE` so the same semantic view defect cannot silently pass static XML parsing again.
- No model, field, method, ACL, business workflow, ownership, or dependency architecture was redesigned.

## 19.0.2.0.0

- Rebuilt from all original active FleetOne Component source while excluding every basename beginning with `0`.
- Replaced all eight legacy `_sql_constraints` blocks with Odoo 19 `models.Constraint` declarations.
- Added controlled Receive, Install, Remove, Replace and Scrap lifecycle workflows with immutable history.
- Made `fleetone.component.registry` the sole physical component source of truth and derived Unit primary-component shortcuts from active installations.
- Reclaimed `fleetone.vehicle.component.type` and `fleetone.vehicle.component` ownership transferred by the corrected Vehicle addon as compatibility façades over the canonical component architecture.
- Hardened lifecycle event and component-reading history against ordinary write/delete mutation.
- Converted component meter `vehicle_id` into a reading-time Unit snapshot so removal does not erase historical Unit association.
- Consolidated duplicate security architectures; compatibility group/rule XML IDs remain stable without changing active authorization.
- Removed future-addon speculative Reference choices and bounded references to declared standard/predecessor models.
- Moved cron business logic into model methods and kept cron XML declarative.
- Prevented production loading of dogfooding/sample records.
- Added professional Component Registry workflow UI, smart buttons, body action, One2many row actions, Unit integration, settings, search/list quality, and analysis continuity.
- Added 28 meaningful Odoo test methods plus deterministic source/static validation and enterprise evidence documents.

