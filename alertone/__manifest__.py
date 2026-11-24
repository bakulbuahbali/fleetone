{
    'name': 'AlertOne',
    'version': '19.0.1.0.6',
    'summary': 'Enterprise Alert & Notification Management System',
    'description': '''
AlertOne - Enterprise Alert & Notification Management System for Odoo 19 CE.
Centralized alert lifecycle, recipient groups, snooze, reminders, escalation,
notifications, audit history, dashboards, and bridge-ready APIs.
    ''',
    'category': 'Productivity',
    'author': 'PT Dua Empat Tujuh Open Source',
    'website': 'https://odoocamp.net',
    'license': 'LGPL-3',
    'depends': ['base', 'mail', 'bus', 'web'],
    'data': [
        'security/alert_security.xml',
        'security/ir.model.access.csv',
        'data/alert_sequence.xml',
        'data/alert_master_data.xml',
        'data/alert_activity_type.xml',
        'data/alert_mail_template.xml',
        'data/alert_cron.xml',
        'views/alert_views.xml',
        'views/alert_rule_views.xml',
        'views/alert_master_views.xml',
        'views/alert_recipient_group_views.xml',
        'views/alert_history_views.xml',
        'views/alert_delivery_views.xml',
        'views/alert_dashboard_views.xml',
        'views/res_config_settings_views.xml',
        'views/alert_test_lab_views.xml',
        'views/alert_menu.xml',
    ],
    'demo': [
        'demo/alert_demo.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'alertone/static/src/services/alertone_popup_service.js',
            'alertone/static/src/scss/alertone_popup.scss',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
}
