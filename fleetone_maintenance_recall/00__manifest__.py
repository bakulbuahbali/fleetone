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

    "depends": [
        # Odoo core (19.0)
        "base",
        "mail",
        "fleet",

        # FleetOne core/minimal integrasi recall
        "fleetone_base",
        "fleetone_security",
        "fleetone_vehicle",
        "fleetone_repair",
        "fleetone_tickler",
        "fleetone_reporting",
        "fleetone_integration",
    ],

    "data": [
        "security/security_groups.xml",
        "security/record_rules.xml",
        "security/ir.model.access.csv",

        "data/sequence_data.xml",
        "data/activity_types.xml",
        "data/mail_template_data.xml",
        "data/cron_reminder.xml",
        "data/server_actions.xml",

        "views/menuitems.xml",
        "views/actions.xml",
        "views/recall_campaign_views.xml",
        "views/recall_unit_line_views.xml",

        "views/vehicle_views_inherit.xml",
        "views/repair_views_inherit.xml",
        "views/tickler_views_inherit.xml",

        "report/recall_campaign_report_templates.xml",
        "report/recall_campaign_report_actions.xml",
    ],

    "demo": [
        "demo/recall_demo.xml",
    ],

    "images": ["static/description/icon.png"],
}
