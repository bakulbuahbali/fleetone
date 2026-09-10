# -*- coding: utf-8 -*-
{
    "name": "FleetOne Mobile",
    "summary": "Enterprise mobile/PWA access, trusted devices, secure sessions, offline sync, field evidence and mobile inbox for FleetOne.",
    "description": "file:README.md",
    "version": "19.0.2.0.1",
    "category": "Operations/Fleet",
    "author": "FleetOne",
    "license": "LGPL-3",
    "application": False,
    "installable": True,
    "auto_install": False,
    "depends": [
        "base", "web", "mail", "fleet", "hr",
        "fleetone_base", "fleetone_security", "fleetone_vehicle", "fleetone_driver",
        "fleetone_tracker", "fleetone_meter", "fleetone_fuel", "fleetone_assignment",
        "fleetone_trip", "fleetone_workshop", "fleetone_alerts"
    ],
    "data": [
        "security/fleetone_mobile_security.xml",
        "security/ir.model.access.csv",
        "security/fleetone_mobile_rules.xml",
        "data/fleetone_mobile_sequences.xml",
        "data/fleetone_mobile_parameters.xml",
        "data/fleetone_mobile_cron.xml",
        "views/mobile_device_views.xml",
        "views/mobile_session_views.xml",
        "views/mobile_sync_views.xml",
        "views/mobile_push_views.xml",
        "views/mobile_media_views.xml",
        "views/mobile_gps_views.xml",
        "wizards/device_pairing_wizard_views.xml",
        "wizards/push_test_wizard_views.xml",
        "views/predecessor_inherit_views.xml",
        "views/res_config_settings_views.xml",
        "views/mobile_pwa_templates.xml",
        "views/mobile_menu.xml",
        "report/mobile_reports.xml",
        "report/mobile_report_templates.xml"
    ],
    "assets": {
        "web.assets_frontend": [
            "fleetone_mobile/static/src/js/pwa_boot.js",
            "fleetone_mobile/static/src/css/pwa.css"
        ]
    },
}
