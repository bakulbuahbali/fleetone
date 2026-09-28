
# FleetOne Tire — Legacy / Backup Reconciliation

The supplied Tire folder contains `00__manifest__.py` and `models/00__init__.py`; both are excluded because their basenames begin with `0`.

The active `__manifest__.py`, `models/models.py`, controller and view/template files are Odoo tutorial scaffolds. They do not contain executable Tire business models. Their filenames are retained as safe compatibility stubs, but the nonexistent tutorial model is not recreated.

The active ACL XML ID `access_fleetone_tire_fleetone_tire` is preserved for upgrade compatibility and redirected to the real `fleetone.tire` model with Tire User access and no unlink. This preserves the stable XML-ID contract without preserving the unsafe `base.group_user` full-CRUD defect.

