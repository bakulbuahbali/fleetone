
# -*- coding: utf-8 -*-
{
    "name": "FleetOne Inventory Transfer",
    "summary": "FleetWise-style controlled inventory transfers between FleetOne stock locations.",
    "description": "file:README.md",
    "version": "19.0.2.0.0",
    "category": "Inventory/Inventory",
    "author": "FleetOne",
    "license": "LGPL-3",
    "application": False,
    "installable": True,
    "auto_install": False,
    "depends": [
        "base",
        "mail",
        "stock",
        "web",
        "fleetone_inventory",
        "fleetone_tracker",
    ],
    "data": [
        "security/ir.model.access.csv",
        "security/transfer_record_rules.xml",
        "data/transfer_sequence.xml",
        "report/transfer_report_templates.xml",
        "report/transfer_report.xml",
        "views/transfer_views.xml",
        "views/stock_picking_views.xml",
        "views/transfer_menu.xml",
    ],
}

