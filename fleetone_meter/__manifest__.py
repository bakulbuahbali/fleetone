# -*- coding: utf-8 -*-
{
    "name": "FleetOne - Meter Management",
    "summary": "Enterprise odometer, hour-meter, replacement, continuity, and meter-history control for FleetOne.",
    "description": "file:README.md",
    "version": "19.0.2.2.0",
    "category": "Operations/Fleet",
    "author": "FleetOne",
    "license": "LGPL-3",
    "application": True,
    "installable": True,
    "auto_install": False,
    "sequence": 230,
    "depends": [
        "base",
        "web",
        "mail",
        "contacts",
        "fleet",
        "uom",

        # FleetOne dependency order: addon #12 may only depend on #1-#11.
        "fleetone_base",
        "fleetone_security",
        "fleetone_vendor",
        "fleetone_cost",
        "fleetone_vehicle",
        "fleetone_component",
        "fleetone_driver",
        "fleetone_license_cert",
        "fleetone_license",
        "fleetone_documents",
        "fleetone_tracker",
    ],
    "data": [
        "security/meter_security.xml",
        "security/ir.model.access.csv",
        "security/record_rules.xml",

        "data/sequence_data.xml",

        "views/meter_rule_views.xml",
        "views/meter_reading_views.xml",
        "views/meter_replacement_views.xml",
        "views/meter_views.xml",
        "wizards/meter_replace_wizard_views.xml",
        "wizards/meter_recalculate_wizard_views.xml",
        "wizards/meter_close_gap_wizard_views.xml",

        "views/fleet_vehicle_views.xml",
        "views/tracker_history_views.xml",
        "views/tracker_unit_views.xml",
        "views/transfer_unit_wizard_views.xml",
        "views/document_views.xml",
        "views/res_config_settings_views.xml",

        "report/meter_history_report.xml",
        "views/menus.xml",

        # Active original scaffold filenames kept as valid no-op compatibility files.
        "views/views.xml",
        "views/templates.xml",
    ],
    "demo": [
        "demo/demo.xml",
    ],
    "post_init_hook": "post_init_hook",
}

