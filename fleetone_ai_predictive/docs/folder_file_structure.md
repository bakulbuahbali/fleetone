fleetone_ai_predictive/
├─ __init__.py
├─ __manifest__.py
├─ README.rst
├─ LICENSE
├─ setup/
│  └─ __init__.py
├─ security/
│  ├─ ir.model.access.csv
│  ├─ fleetone_ai_groups.xml              # Groups: Predictive User/Manager/ML Engineer
│  └─ fleetone_ai_rules.xml               # Record rules per company/department/location
├─ data/
│  ├─ fleetone_ai_sequences.xml           # Sequence: AIPRED/.... for models & runs
│  ├─ fleetone_ai_cron.xml                # Cron: feature build, training, scoring, drift check
│  ├─ fleetone_ai_mail_templates.xml      # Mail: anomaly alert, failure risk, forecast notice
│  ├─ fleetone_ai_parameters.xml          # System params & default thresholds
│  ├─ fleetone_ai_demo_data.xml           # (optional) demo pipelines, models, alerts
│  ├─ fleetone_ai_server_actions.xml      # Server actions for quick retrain/rescore
│  └─ fleetone_ai_tags.xml                # Category/labels for models & features
├─ models/
│  ├─ __init__.py
│  ├─ ai_feature_store.py                 # Snapshot & online features from RO/PM/Fluid/Inv
│  ├─ ai_dataset.py                       # Training dataset versions, schema, stats
│  ├─ ai_model_registry.py                # Registry of models, versions, metrics, lineage
│  ├─ ai_pipeline.py                      # ETL/feature pipelines, transformations
│  ├─ ai_training_run.py                  # Training runs, params, metrics, artifacts
│  ├─ ai_scoring_run.py                   # Batch/online scoring logs
│  ├─ ai_service.py                       # High-level service: train(), score(), evaluate()
│  ├─ ai_alert.py                         # Alerts (anomaly, forecast breach, failure risk)
│  ├─ ai_forecast_plan.py                 # Forecast objects (fuel usage, cost, downtime)
│  ├─ ai_prediction_result.py             # Per-entity predictions (vehicle/driver/component)
│  ├─ ai_monitoring.py                    # Data/Model drift, SLA, freshness
│  ├─ ai_explanation.py                   # SHAP/feature importance storage (optional)
│  ├─ x_fleet_inherit.py                  # _inherit: fleet.vehicle (risk_score, failure_eta, ...)
│  ├─ x_maintenance_inherit.py            # _inherit: maintenance.request/repair.order links
│  ├─ x_fuel_inherit.py                   # _inherit: fluid/fuel ticket models
│  └─ x_tire_inherit.py                   # _inherit: tire inventory/usage for tire-life prediction
├─ wizards/
│  ├─ __init__.py
│  ├─ wiz_build_features.py               # Build features for a date range/entities
│  ├─ wiz_train_model.py                  # Select target, algo, hyperparams, CV
│  ├─ wiz_score_now.py                    # Ad-hoc scoring vehicles/drivers
│  ├─ wiz_backtest.py                     # Backtest window, metrics, charts
│  └─ wiz_generate_forecast.py            # Create forecast plans & what-if
├─ controllers/
│  ├─ __init__.py
│  └─ ai_api.py                           # (opsional) JSON endpoints for dashboards/integrations
├─ views/
│  ├─ menu_root.xml                       # Menu FleetOne ▸ AI Predictive
│  ├─ ai_feature_store_views.xml
│  ├─ ai_dataset_views.xml
│  ├─ ai_model_registry_views.xml
│  ├─ ai_pipeline_views.xml
│  ├─ ai_training_run_views.xml
│  ├─ ai_scoring_run_views.xml
│  ├─ ai_alert_views.xml                  # Tree/kanban/form + smart buttons ke RO/Vehicle
│  ├─ ai_forecast_plan_views.xml
│  ├─ ai_prediction_result_views.xml
│  ├─ ai_monitoring_views.xml
│  ├─ ai_explanation_views.xml
│  ├─ x_fleet_inherit_views.xml           # Tambah tab "AI Insights" di kendaraan
│  ├─ x_maintenance_inherit_views.xml     # Tambah panel rekomendasi di Repair Orders
│  └─ action_windows.xml                  # Actions, search views, filters, favorites
├─ report/
│  ├─ ai_reports_actions.xml              # Actions untuk QWeb & XLSX
│  ├─ ai_report_templates.xml             # QWeb: Risk heatmap, PM forecast, Anomaly listing
│  └─ ai_xlsx_export.py                   # Ekspor dataset/metrics (xlsxwriter)
├─ static/
│  ├─ description/
│  │  ├─ icon.png
│  │  └─ index.html
│  └─ src/
│     ├─ js/
│     │  ├─ ai_dashboard.esm.js           # OWL dashboard: KPI tiles, trend, heatmap
│     │  └─ ai_charts.esm.js              # Custom widgets (no external libs selain Odoo)
│     ├─ xml/
│     │  └─ ai_dashboard_templates.xml    # QWeb templates untuk dashboard/kanban
│     └─ scss/
│        └─ ai_styles.scss
├─ i18n/
│  └─ id.po
└─ tests/
   ├─ __init__.py
   ├─ test_feature_build.py
   ├─ test_training_pipeline.py
   ├─ test_scoring_and_alerts.py
   └─ test_forecast_generation.py