
# FleetOne Tire — Corrected Structure

```text
fleetone_tire/
├── __init__.py
├── __manifest__.py
├── README.md
├── SECURITY.md
├── CHANGELOG.md
├── LICENSE
├── models/
│   ├── common.py
│   ├── tire_definition.py
│   ├── tire_manufacturer.py
│   ├── tire_location.py
│   ├── tire.py
│   ├── tire_move.py
│   ├── tire_flat.py
│   ├── tire_retread.py
│   ├── tire_inspection.py
│   ├── vehicle_extension.py
│   ├── meter_extension.py
│   ├── fuel_extension.py
│   ├── part_extension.py
│   ├── purchase_extension.py
│   └── vendor_extension.py
├── wizards/
│   ├── tire_move_wizard.py
│   ├── tire_scrap_wizard.py
│   ├── tire_create_from_purchase_wizard.py
│   └── tire_bulk_inspection_wizard.py
├── security/
├── data/
├── views/
├── report/
├── tests/
├── scripts/
└── docs/
```

`models/models.py`, `controllers/controllers.py`, `views/views.xml`, `views/templates.xml`, and `demo/demo.xml` are retained as harmless compatibility filenames from the active baseline. No basename beginning with `0` is shipped.

