# -*- coding: utf-8 -*-
{
{
    "name": "FleetOne Mobile (PWA + API)",
    "summary": "PWA & Mobile API untuk driver/operator: pairing device, offline forms, delta-sync, geofencing, push alerts.",
    "description": "file:README.md",
    "version": "19.0.1.0.0",
    "category": "Operations/Fleet",
    "license": "LGPL-3",
    "author": "FleetOne Team",
    "website": "https://example.com/fleetone",
    "application": False,
    "installable": True,
    "maintainers": ["fleetone-core"],
    "support": "support@example.com",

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

