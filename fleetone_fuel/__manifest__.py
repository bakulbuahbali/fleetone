


# -*- coding: utf-8 -*-
{
    "name": "FleetOne Fuel Management",
    "summary": "Enterprise fuel tickets, tanks, pumps, pump import, MPG/GPH, tank WAC and anomaly control for FleetOne.",
    "description": "file:README.md",
    "version": "19.0.2.1.2",
    "category": "Operations/Fleet",
    "author": "FleetOne",
    "license": "LGPL-3",
    "application": True,
    "installable": True,
    "auto_install": False,
    "sequence": 260,
    "depends": [
        "base", "web", "mail", "contacts", "fleet", "uom", "stock",
        "fleetone_base", "fleetone_security", "fleetone_vendor", "fleetone_cost",
        "fleetone_vehicle", "fleetone_driver", "fleetone_documents",
        "fleetone_meter", "fleetone_inventory", "fleetone_fluid"
    ],
    "data": [
        "security/fuel_security.xml",
        "security/ir.model.access.csv",
        "security/fuel_record_rules.xml",
        "data/fuel_sequence.xml",
        "data/mail_activity_type.xml",
        "data/fuel_cron.xml",
        "views/fuel_type_views.xml",
        "views/fuel_tank_views.xml",
        "views/fuel_pump_views.xml",
        "views/fuel_ticket_views.xml",
        "views/tank_receipt_views.xml",
        "views/import_batch_views.xml",
        "views/recovery_run_views.xml",
        "wizards/post_tickets_wizard_views.xml",
        "wizards/recalculate_tickets_wizard_views.xml",
        "wizards/import_pump_wizard_views.xml",
        "wizards/update_tank_wizard_views.xml",
        "wizards/recover_tickets_wizard_views.xml",
        "wizards/void_ticket_wizard_views.xml",
        "views/fleet_vehicle_views.xml",
        "views/stock_views.xml",
        "views/document_views.xml",
        "views/res_config_settings_views.xml",
        "report/fuel_ticket_report.xml",
        "views/fuel_menu.xml"
    ],
}
