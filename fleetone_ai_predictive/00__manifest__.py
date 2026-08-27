# -*- coding: utf-8 -*-
{
    "name": "FleetOne AI Predictive",
    "summary": "Predictive maintenance, anomaly detection, forecasting, and risk scoring for FleetOne (Odoo 19 CE).",
    "description": """
FleetOne AI Predictive (Odoo 19 CE)
===================================
Modul AI untuk ekosistem FleetOne:
- Predictive maintenance (failure risk, ETA)
- Anomaly detection (fuel/fluid usage, meter drift)
- Forecasting (biaya, downtime, fuel)
- Risk scoring (vehicle/driver/component)
Integrasi rapat dengan modul fleet Odoo & 39 modul FleetOne lainnya.
""",
    "version": "19.0.1.0.0",
    "category": "Operations/Fleet",
    "website": "https://odoo.example/fleetone",
    "author": "FleetOne Team",
    "maintainers": ["fleetone-core"],
    "license": "LGPL-3",
    "application": True,
    "installable": True,
    "sequence": 160,

    # === Hard depends: Odoo 19 CE core + 39 modul FleetOne ===
    "depends": [
        # Odoo core (wajib)
        "base",
        "web",
        "mail",
        "fleet",
        "maintenance",

        # FleetOne baseline & security
        "fleetone_base",
        "fleetone_security",

        # Integrasi, reporting, mobile, dashboard
        "fleetone_reporting",
        "fleetone_integration",
        "fleetone_mobile",
        "fleetone_dashboard",

        # Master data & entitas inti
        "fleetone_vehicle",
        "fleetone_component",
        "fleetone_license",
        "fleetone_documents",
        "fleetone_tracker",
        "fleetone_driver",

        # Compliance/sertifikasi/pelanggaran/insurance
        "fleetone_license_cert",
        "fleetone_violation",
        "fleetone_compliance",
        "fleetone_insurance",

        # Operasional & penugasan
        "fleetone_assignment",
        "fleetone_trip",
        "fleetone_workshop",
        "fleetone_repair",
        "fleetone_maintenance_history",

        # PM & meter/fluids/fuel/tire
        "fleetone_pm",
        "fleetone_meter",
        "fleetone_fluid",
        "fleetone_fuel",
        "fleetone_tire",

        # Inventory/purchase/transfer/supplies/tools
        "fleetone_inventory",
        "fleetone_purchase",
        "fleetone_transfer",
        "fleetone_supplies",
        "fleetone_tool",
        "fleetone_tool_inventory",

        # Biaya/vendor/kontrak/alerts/tickler/recall
        "fleetone_cost",
        "fleetone_vendor",
        "fleetone_contract",
        "fleetone_alerts",
        "fleetone_tickler",
        "fleetone_recall",

        # Payroll/Time
        "fleetone_payroll_time",
    ],

    # === Data & Views (urutkan agar aman saat instal) ===
    "data": [
        # Security
        "security/ir.model.access.csv",
        "security/fleetone_ai_groups.xml",
        "security/fleetone_ai_rules.xml",

        # Data & konfigurasi
        "data/fleetone_ai_sequences.xml",
        "data/fleetone_ai_parameters.xml",
        "data/fleetone_ai_cron.xml",
        "data/fleetone_ai_mail_templates.xml",
        "data/fleetone_ai_server_actions.xml",
        "data/fleetone_ai_tags.xml",

        # Menu & Views
        "views/menu_root.xml",
        "views/ai_feature_store_views.xml",
        "views/ai_dataset_views.xml",
        "views/ai_model_registry_views.xml",
        "views/ai_pipeline_views.xml",
        "views/ai_training_run_views.xml",
        "views/ai_scoring_run_views.xml",
        "views/ai_alert_views.xml",
        "views/ai_forecast_plan_views.xml",
        "views/ai_prediction_result_views.xml",
        "views/ai_monitoring_views.xml",
        "views/ai_explanation_views.xml",

        # Inherit dari modul lain
        "views/x_fleet_inherit_views.xml",
        "views/x_maintenance_inherit_views.xml",

        # Actions (window/search/filter/favorite)
        "views/action_windows.xml",

        # Report
        "report/ai_reports_actions.xml",
        "report/ai_report_templates.xml",

        # Deskripsi aplikasi
        "static/description/index.html",
    ],

    # "demo": ["data/fleetone_ai_demo_data.xml"],  # aktifkan bila perlu

    # === Assets (Odoo 19 CE) ===
    "assets": {
        "web.assets_backend": [
            "fleetone_ai_predictive/static/src/scss/ai_styles.scss",
            "fleetone_ai_predictive/static/src/js/ai_dashboard.esm.js",
            "fleetone_ai_predictive/static/src/js/ai_charts.esm.js",
        ],
        "web.assets_qweb": [
            "fleetone_ai_predictive/static/src/xml/ai_dashboard_templates.xml",
        ],
    },

    # Gambar icon untuk Apps
    "images": ["static/description/icon.png"],

    # Hooks (opsional)
    # "pre_init_hook": "pre_init_hook",
    # "post_init_hook": "post_init_hook",
    # "uninstall_hook": "uninstall_hook",

    # Dependensi eksternal (biarkan kosong dulu; isi hanya jika benar-benar dipakai)
    # "external_dependencies": {
    #     "python": ["scikit-learn", "pandas", "numpy"],
    #     "bin": [],
    # },
}
