
# -*- coding: utf-8 -*-
{
    "name": "FleetOne Vehicle",
    "summary": "Enterprise Unit Master controls for FleetOne on Odoo 19 Community.",
    "description": "file:README.md",
    "version": "19.0.2.0.0",
    "category": "Operations/Fleet",
    "author": "FleetOne",
    "license": "LGPL-3",
    "application": False,
    "installable": True,
    "depends": [
        "base",
        "mail",
        "fleet",
        "fleetone_base",
        "fleetone_security",
        "fleetone_vendor",
        "fleetone_cost",
    ],
    "data": [
        "security/ir.model.access.csv",
        "security/fleetone_vehicle_rules.xml",
        "data/fleetone_vehicle_sequence.xml",
        "data/fleetone_vehicle_condition_data.xml",
        "data/fleetone_vehicle_native_defaults.xml",
        "views/vehicle_condition_views.xml",
        "views/vehicle_picture_views.xml",
        "views/res_partner_views.xml",
        "wizards/change_unit_id_wizard_views.xml",
        "views/fleet_vehicle_views.xml",
        "views/menu.xml",
    ],
}

