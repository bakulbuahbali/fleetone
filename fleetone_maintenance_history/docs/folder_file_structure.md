fleetone_maintenance_history/
├── __init__.py
├── __manifest__.py
├── README.md
├── SECURITY.md
├── CHANGELOG.md
├── CODEX_REPORT.md
├── LICENSE
├── controllers/                 # compatibility only; no public routes
├── models/
│   ├── common.py
│   ├── maintenance_history.py   # protected header + Job/Labor/Part snapshots
│   ├── saved_filter.py
│   ├── source_bridge.py         # Job/Labor/Part source hooks
│   ├── repair_order.py
│   ├── workshop_order.py
│   ├── fleet_vehicle.py
│   └── res_config_settings.py
├── wizards/
│   ├── maintenance_history_filter_wizard.py
│   └── maintenance_history_bulk_print_wizard.py
├── security/
├── data/
├── views/
├── report/
├── tests/
├── scripts/
├── docs/
├── demo/
└── static/description/

