# Full Structural Inventory

## Original active source
The latest supplied `fleetone_maintenance_recall` is a generic Odoo tutorial scaffold: minimal `base` manifest, commented fake model/controller/views/demo and a historical ACL row pointing to the fake tutorial model. A richer `00__manifest__.py` exists but is excluded because digit-prefixed files are user-declared backups.

## Final ownership
- Owned persistent: `fleetone.maintenance.recall.checkpoint` — immutable maintenance-review evidence only.
- Owned transient: `fleetone.maintenance.recall.review.wizard`.
- Extension: `fleetone.recall.campaign` — maintenance priority/review metadata, attention summary and cross-domain smart navigation.
- Reused owners: `fleetone_recall`, `fleetone_repair`, `fleetone_workshop`, `fleetone_maintenance_history`, `fleetone_alerts`, `fleetone_integration`, `fleetone_ai_predictive`.
- Explicitly not created: parallel Recall Campaign, Recall Unit, Repair Order, Tickler, Workshop Order, History, Alert or AI Prediction owner.
