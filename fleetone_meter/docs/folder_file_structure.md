# FleetOne Meter — Folder/File Structure

This filename is preserved from the active original `fleetone_meter` documentation.
The content is updated to describe the corrected Odoo 19 addon rather than the old
unfinished scaffold.

```text
fleetone_meter/
├── __init__.py
├── __manifest__.py
├── hooks.py
├── README.md
├── SECURITY.md
├── CHANGELOG.md
├── CODEX_REPORT.md
├── LICENSE
├── controllers/
│   ├── __init__.py
│   └── controllers.py                 # preserved active no-op scaffold; no public routes
├── data/
│   └── sequence_data.xml
├── demo/
│   └── demo.xml                       # preserved harmless active demo scaffold
├── models/
│   ├── __init__.py
│   ├── models.py                      # preserved active no-op scaffold filename
│   ├── meter.py                       # authoritative Meter Master
│   ├── meter_reading.py               # authoritative Meter Reading evidence
│   ├── meter_replacement.py           # immutable replacement evidence
│   ├── meter_rule.py                  # validation policy
│   ├── fleet_vehicle_inherit.py
│   ├── fleet_odometer_inherit.py
│   ├── tracker_unit_inherit.py
│   ├── tracker_history_inherit_meter.py
│   ├── transfer_unit_wizard_inherit.py
│   ├── document_inherit.py
│   ├── res_company.py
│   └── res_config_settings.py
├── wizards/
│   ├── __init__.py
│   ├── meter_replace_wizard.py
│   ├── meter_replace_wizard_views.xml
│   ├── meter_recalculate_wizard.py
│   ├── meter_recalculate_wizard_views.xml
│   ├── meter_close_gap_wizard.py
│   └── meter_close_gap_wizard_views.xml
├── security/
│   ├── meter_security.xml
│   ├── ir.model.access.csv
│   └── record_rules.xml
├── views/
│   ├── meter_views.xml
│   ├── meter_reading_views.xml
│   ├── meter_replacement_views.xml
│   ├── meter_rule_views.xml
│   ├── fleet_vehicle_views.xml
│   ├── tracker_unit_views.xml
│   ├── tracker_history_views.xml
│   ├── transfer_unit_wizard_views.xml
│   ├── document_views.xml
│   ├── res_config_settings_views.xml
│   ├── menus.xml
│   ├── views.xml                      # preserved active no-op scaffold filename
│   └── templates.xml                  # preserved active no-op scaffold filename
├── report/
│   └── meter_history_report.xml
├── tests/
│   ├── __init__.py
│   ├── common.py
│   ├── test_meter_master.py
│   ├── test_meter_reading.py
│   ├── test_meter_replacement.py
│   └── test_meter_integration_security.py
├── scripts/
│   └── validate_manifest.py
└── docs/
    ├── folder_file_structure.md
    ├── ARCHITECTURE.md
    ├── SECURITY_MATRIX.md
    ├── RUNTIME_TESTING.md
    └── FLEETONE_METER_*.md
```

Every basename beginning with digit `0` is intentionally absent from the production
package because those files are user-designated backups/history.

