# -*- coding: utf-8 -*-
{
    "name": "FleetOne Dashboard",
    "summary": "Enterprise KPI command center, visualization, trends, refresh evidence, and drill-down for FleetOne.",
    "description": "file:README.md",
    "version": "19.0.2.0.0",
    "category": "Operations/Fleet",
    "author": "FleetOne",
    "license": "LGPL-3",
    "application": True,
    "installable": True,
    "auto_install": False,
    "sequence": 370,
    "depends": [
        "base", "web", "mail", "contacts", "fleet", "hr",
        "fleetone_base", "fleetone_security", "fleetone_vehicle", "fleetone_driver",
        "fleetone_tracker", "fleetone_alerts", "fleetone_reporting"
    ],
    "data": [
        "security/fleetone_dashboard_security.xml",
        "security/ir.model.access.csv",
        "security/fleetone_dashboard_rules.xml",
        "data/fleetone_dashboard_sequence.xml",
        "data/fleetone_dashboard_default_workspaces.xml",
        "data/fleetone_dashboard_cron.xml",
        "views/dashboard_workspace_views.xml",
        "views/dashboard_tile_views.xml",
        "views/dashboard_metric_snapshot_views.xml",
        "views/dashboard_refresh_run_views.xml",
        "views/dashboard_saved_view_views.xml",
        "views/tracker_rate_dashboard_bridge_views.xml",
        "wizards/dashboard_period_wizard_views.xml",
        "wizards/dashboard_refresh_wizard_views.xml",
        "wizards/dashboard_export_wizard_views.xml",
        "views/dashboard_client_action.xml",
        "views/predecessor_inherit_views.xml",
        "views/res_config_settings_views.xml",
        "views/dashboard_menu.xml",
        "report/dashboard_reports.xml",
        "report/dashboard_report_templates.xml"
    ],
    "assets": {
        "web.assets_backend": [
            "fleetone_dashboard/static/src/js/dashboard.esm.js",
            "fleetone_dashboard/static/src/xml/dashboard_templates.xml",
            "fleetone_dashboard/static/src/scss/dashboard.scss"
        ]
    },
}
