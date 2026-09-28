# -*- coding: utf-8 -*-
{
    "name": "FleetOne Tickler",
    "summary": "FleetWise-style Unit Ticklers, due work reminders, pre-trip findings and repair handoff.",
    "description": "file:README.md",
    "version": "19.0.2.0.3",
    "category": "Fleet/Maintenance",
    "author": "FleetOne Team",
    "license": "LGPL-3",
    "application": False,
    "installable": True,
    "auto_install": False,
    "depends": [
        "base",
        "mail",
        "web",
        "fleet",
        "fleetone_base",
        "fleetone_vehicle",
        "fleetone_pm",
    ],
    "data": [
        "security/tickler_security.xml",
        "security/ir.model.access.csv",
        "security/tickler_record_rules.xml",
        "data/tickler_sequence.xml",
        "data/tickler_category_data.xml",
        "data/tickler_cron.xml",
        "views/tickler_category_views.xml",
        "views/tickler_template_views.xml",
        "views/tickler_views.xml",
        "views/tickler_event_views.xml",
        "views/tickler_wizard_views.xml",
        "views/fleet_vehicle_views.xml",
        "views/pm_repair_code_views.xml",
        "views/res_config_settings_views.xml",
        "report/tickler_report_templates.xml",
        "report/tickler_reports.xml",
        "views/tickler_menus.xml",
    ],
}



