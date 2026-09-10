{
    "name": "FleetOne AI Predictive",
    "summary": "Interpretable predictive maintenance, anomaly risk, forecasting, model governance, and explanation for FleetOne.",
    "description": "file:README.md",
    "version": "19.0.2.0.2",
    "category": "Operations/Fleet",
    "author": "FleetOne",
    "license": "LGPL-3",
    "application": True,
    "installable": True,
    "auto_install": False,
    "sequence": 160,
    "depends": [
        "base", "web", "mail", "fleet", "hr",
        "fleetone_base", "fleetone_security", "fleetone_vehicle", "fleetone_component",
        "fleetone_tracker", "fleetone_meter", "fleetone_fluid", "fleetone_fuel", "fleetone_tire",
        "fleetone_pm", "fleetone_repair", "fleetone_recall", "fleetone_assignment", "fleetone_trip",
        "fleetone_violation", "fleetone_contract", "fleetone_insurance", "fleetone_compliance",
        "fleetone_alerts", "fleetone_reporting", "fleetone_dashboard", "fleetone_integration", "fleetone_mobile"
    ],
    "data": [
        "security/fleetone_ai_security.xml", "security/ir.model.access.csv", "security/fleetone_ai_rules.xml",
        "data/fleetone_ai_sequences.xml", "data/fleetone_ai_parameters.xml", "data/fleetone_ai_default_model.xml", "data/fleetone_ai_cron.xml",
        "views/ai_feature_snapshot_views.xml", "views/ai_dataset_views.xml", "views/ai_model_profile_views.xml",
        "views/ai_training_run_views.xml", "views/ai_scoring_run_views.xml", "views/ai_prediction_views.xml",
        "views/ai_forecast_views.xml", "views/ai_monitoring_views.xml", "views/ai_explanation_views.xml",
        "wizards/ai_build_features_wizard_views.xml", "wizards/ai_train_model_wizard_views.xml",
        "wizards/ai_score_now_wizard_views.xml", "wizards/ai_forecast_wizard_views.xml",
        "views/predecessor_inherit_views.xml", "views/res_config_settings_views.xml", "views/ai_menu.xml",
        "report/ai_reports.xml", "report/ai_report_templates.xml"
    ],
    "images": ["static/description/icon.png"],
}
