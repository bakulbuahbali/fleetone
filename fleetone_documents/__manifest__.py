# -*- coding: utf-8 -*-
{
    "name": "FleetOne - Documents",
    "summary": "Enterprise digital document register, versioned evidence, retention, and expiry control for FleetOne.",
    "description": "file:README.md",
    "version": "19.0.2.1.1",
    "category": "Operations/Fleet",
    "author": "FleetOne",
    "license": "LGPL-3",
    "application": True,
    "installable": True,
    "auto_install": False,
    "sequence": 210,
    "depends": [
        # Odoo 19 CE foundations used directly by the source.
        "base",
        "web",
        "mail",
        "contacts",
        "hr",
        "fleet",
        "uom",
        "stock",
        "account",
        "analytic",
        "portal",
        "auth_signup",

        # FleetOne dependency order: addon #10 may only depend on #1-#9.
        "fleetone_base",
        "fleetone_security",
        "fleetone_vendor",
        "fleetone_cost",
        "fleetone_vehicle",
        "fleetone_component",
        "fleetone_driver",
        "fleetone_license_cert",
        "fleetone_license",
    ],
    "data": [
        "security/fleetone_documents_security.xml",
        "security/ir.model.access.csv",
        "security/record_rules.xml",

        "data/sequence_data.xml",
        "data/document_type_data.xml",
        "data/activity_type_data.xml",
        "data/cron_data.xml",

        "views/document_type_views.xml",
        "views/document_tag_views.xml",
        "views/document_views.xml",
        "views/document_line_views.xml",
        "views/driver_document_compat_views.xml",

        "views/fleet_vehicle_views.xml",
        "views/fleetone_driver_views.xml",
        "views/hr_employee_views.xml",
        "views/component_views.xml",
        "views/res_partner_views.xml",
        "views/license_cert_views.xml",
        "views/license_views.xml",
        "views/stock_picking_views.xml",
        "views/res_config_settings_views.xml",

        "wizards/document_upload_wizard_views.xml",
        "wizards/document_link_wizard_views.xml",
        "wizards/document_reassign_wizard_views.xml",

        "views/menus.xml",
    ],
    "demo": [
        "demo/demo.xml",
    ],
}

