# -*- coding: utf-8 -*-
{
    "name": "FleetOne Mobile (PWA + API)",
    "summary": "PWA & Mobile API untuk driver/operator: pairing device, offline forms, delta-sync, geofencing, push alerts.",
    "description": "file:README.md",
    "version": "19.0.1.0.0",
    "category": "Operations/Fleet",
    "license": "LGPL-3",
    "author": "FleetOne Team",
    "website": "https://example.com/fleetone",
    "application": False,
    "installable": True,
    "maintainers": ["fleetone-core"],
    "support": "support@example.com",

    # === HARD DEPENDS (minimal & relevan untuk Odoo 19 CE) ===
    # Core Odoo
    "depends": [
        "base",     # ir.config_parameter, ir.sequence, ir.cron, dsb.
        "web",      # assets & QWeb
        "mail",     # chatter, mail.thread
        "portal",   # portal ringan (QR check-in, tracking link)
        "fleet",    # integrasi modul resmi Odoo Fleet
        # FleetOne foundation & security
        "fleetone_base",
        "fleetone_security",
        # Inti data yang diakses dari mobile (inherit/hook)
        "fleetone_vehicle",
        "fleetone_driver",
        "fleetone_assignment",
        "fleetone_trip",
        # Tracking/location stream dari device
        "fleetone_tracker",
        # Fuel log via mobile (foto struk, geo, price)
        "fleetone_fuel",
    ],

    "external_dependencies": {
        "python": [
            "PyJWT",
            "cryptography",
        ],
        "bin": []
    },

    # === Data & Security ===
    "data": [
        # Security
        "security/ir.model.access.csv",
        "security/mobile_record_rules.xml",

        # System params, sequences, templates, crons, groups
        "data/ir_param.xml",
        "data/mobile_sequences.xml",
        "data/mail_template.xml",
        "data/ir_cron.xml",
        "data/mobile_security_groups.xml",

        # Menu & Views
        "views/menuitems.xml",
        "views/mobile_device_views.xml",
        "views/mobile_session_views.xml",
        "views/mobile_sync_queue_views.xml",
        "views/mobile_push_views.xml",
        "views/res_config_settings_views.xml",
        "views/fleet_inherit_views.xml",
        "views/portal_templates.xml",

        # Reports (opsional, tetap dimuat agar siap)
        "report/mobile_activity_report.xml",
    ],

    # === Demo (opsional) ===
    "demo": [
        "demo/demo_records.xml",
        "data/mobile_demo_data.xml",
    ],

    # === QWeb (jika ada) ===
    "qweb": [
        # contoh: "static/src/xml/mobile_badges.xml",
    ],

    # === Assets (Odoo 19 CE) ===
    "assets": {
        "web.assets_frontend": [
            "fleetone_mobile/static/src/js/pwa_boot.js",
            "fleetone_mobile/static/src/css/pwa.css",
            "fleetone_mobile/static/manifest/webmanifest.json",
        ],
        "web.assets_backend": [
            # "fleetone_mobile/static/src/js/admin_widgets.js",
            # "fleetone_mobile/static/src/css/admin.css",
        ],
        "web.assets_common": [
            "fleetone_mobile/static/src/img/icons-192.png",
            "fleetone_mobile/static/src/img/icons-512.png",
        ],
    },

    # === Gambar untuk Apps kanban ===
    "images": [
        "static/description/icon.png",
        "static/description/index.png",
    ],

    # === Hooks (opsional) ===
    "pre_init_hook": None,
    "post_init_hook": None,
    "uninstall_hook": None,
}
