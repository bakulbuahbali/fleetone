# -*- coding: utf-8 -*-
{
    "name": "FleetOne AI Predictive",
    "summary": "Predictive maintenance, anomaly detection, forecasting, and risk scoring for FleetOne (Odoo 19 CE).",
    "description": """
FleetOne AI Predictive (Odoo 19 CE)
===================================
Modul AI untuk ekosistem FleetOne:
- Predictive maintenance (failure risk, ETA)
- Anomaly detection (fuel/fluid usage, meter drift)
- Forecasting (biaya, downtime, fuel)
- Risk scoring (vehicle/driver/component)
Integrasi rapat dengan modul fleet Odoo & 39 modul FleetOne lainnya.
""",
    "version": "19.0.1.0.0",
    "category": "Operations/Fleet",
    "website": "https://odoo.example/fleetone",
    "author": "FleetOne Team",
    "maintainers": ["fleetone-core"],
    "license": "LGPL-3",
    "application": True,
    "installable": True,
    "sequence": 160,

    # any module necessary for this one to work correctly
    'depends': ['base'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'views/views.xml',
        'views/templates.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}

