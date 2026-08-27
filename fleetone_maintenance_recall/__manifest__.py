# -*- coding: utf-8 -*-
{
    "name": "FleetOne Recall Management",
    "summary": "Kelola Recall Campaign kendaraan dan tindakan massal (Repair Order / Tickler) terintegrasi FleetOne.",
    "description": "file:README.md",
    "version": "19.0.1.0.0",
    "author": "FleetOne Project",
    "maintainer": "FleetOne Project",
    "website": "https://example.com/fleetone",
    "license": "LGPL-3",
    "category": "Operations/Fleet",
    "application": False,
    "installable": True,
    "auto_install": False,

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

