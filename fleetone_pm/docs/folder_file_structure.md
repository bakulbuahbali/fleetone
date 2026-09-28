# FleetOne PM — Production File Structure

The production package intentionally contains only addon-owned Odoo source, tests, deterministic validation, and canonical documentation. Digit-prefixed backups, commented tutorial controllers/templates/demo data, caches, logs, temporary evidence, and speculative later-addon bridges are not shipped.

```text
fleetone_pm/
├── __init__.py
├── __manifest__.py
├── README.md
├── CHANGELOG.md
├── SECURITY.md
├── CODEX_REPORT.md
├── models/
│   ├── __init__.py
│   ├── common.py
│   ├── pm_repair_code.py
│   ├── pm_group_line.py
│   ├── pm_group.py
│   ├── unit_pm_schedule.py
│   ├── pm_completion.py
│   ├── fleet_vehicle.py
│   ├── tracker_unit_inherit.py
│   ├── meter_replacement_inherit.py
│   ├── meter_reading_inherit.py
│   ├── fuel_ticket_inherit.py
│   └── res_config_settings.py
├── wizards/
│   ├── __init__.py
│   ├── schedule_sync_wizard.py
│   ├── complete_wizard.py
│   ├── history_baseline_wizard.py
│   └── service_package_wizard.py
├── security/
│   ├── pm_security.xml
│   ├── ir.model.access.csv
│   └── pm_record_rules.xml
├── data/
│   ├── pm_sequence.xml
│   └── pm_cron.xml
├── views/
│   ├── pm_repair_code_views.xml
│   ├── pm_group_line_views.xml
│   ├── pm_group_views.xml
│   ├── unit_pm_schedule_views.xml
│   ├── pm_completion_views.xml
│   ├── pm_wizard_views.xml
│   ├── fleet_vehicle_views.xml
│   ├── tracker_unit_views.xml
│   ├── meter_replacement_views.xml
│   ├── res_config_settings_views.xml
│   └── pm_menus.xml
├── report/
│   ├── pm_report_templates.xml
│   └── pm_reports.xml
├── tests/
│   ├── __init__.py
│   ├── common.py
│   ├── test_pm_core.py
│   └── test_pm_security_ui.py
├── scripts/
│   └── validate_manifest.py
└── docs/
    ├── FLEETONE_PM_ENTERPRISE_DEVELOPMENT_GUARDRAIL.md
    ├── FLEETONE_PM_FULL_STRUCTURAL_INVENTORY.md
    ├── FLEETONE_PM_FEATURE_PRESERVATION_MATRIX.md
    ├── FLEETONE_PM_PREDECESSOR_INTEGRATION.md
    ├── FLEETONE_PM_FLEETWISE_PARITY.md
    ├── FLEETONE_PM_UI_UX_MATRIX.md
    ├── FLEETONE_PM_ENTERPRISE_COMPLETENESS_MATRIX.md
    ├── RUNTIME_TESTING.md
    ├── SOURCE_STATIC_VALIDATION.txt
    └── folder_file_structure.md
```

There are no public website controllers, production demo records, custom JavaScript widgets, duplicate Repair/Workshop engines, or executable references to FleetOne #21+ because none is necessary to satisfy the PM ownership contract.

