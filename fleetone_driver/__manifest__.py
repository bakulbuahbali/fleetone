
# -*- coding: utf-8 -*-
{
    "name": "FleetOne - Driver Management",
    "summary": "Enterprise driver and employee master for FleetOne on Odoo 19 Community.",
    "description": "file:README.md",
    "version": "19.0.2.0.0",
    "category": "Operations/Fleet",
    "author": "FleetOne Project",
    "license": "LGPL-3",
    "application": False,
    "installable": True,
    "auto_install": False,
    "depends": [
        "base",
        "mail",
        "contacts",
        "hr",
        "fleet",
        "fleetone_base",
        "fleetone_security",
        "fleetone_vehicle",
    ],
    "data": [
        "security/fleetone_driver_security.xml",
        "security/ir.model.access.csv",
        "views/driver_note_views.xml",
        "views/driver_status_history_views.xml",
        "views/driver_views.xml",
        "views/hr_employee_views.xml",
        "views/res_partner_views.xml",
        "views/fleet_vehicle_views.xml",
        "wizards/driver_status_wizard_views.xml",
        "views/menus.xml",
    ],
    "demo": [
        "demo/demo.xml",
    ],
}

