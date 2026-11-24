from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase


class TestAlertOneCron(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Alert = cls.env['alertone.alert'].with_context(alertone_skip_notifications=True)
        cls.Rule = cls.env['alertone.alert.rule']
        cls.medium = cls.env.ref('alertone.severity_medium')
        cls.high = cls.env.ref('alertone.severity_high')
        cls.info_type = cls.env.ref('alertone.type_information')
        cls.in_app = cls.env.ref('alertone.channel_in_app')
        cls.rule = cls.Rule.create({
            'name': 'Cron Test Rule',
            'code': 'TEST_CRON_RULE',
            'alert_type_id': cls.info_type.id,
            'default_severity_id': cls.medium.id,
            'trigger_type': 'manual',
            'assigned_user_id': cls.env.user.id,
            'recipient_channel_ids': [(6, 0, [cls.in_app.id])],
            'reminder_interval_minutes': 60,
        })
        cls.escalation = cls.env['alertone.escalation.rule'].create({
            'name': 'Cron Escalation',
            'rule_id': cls.rule.id,
            'level': 1,
            'delay_value': 0,
            'delay_unit': 'minutes',
            'severity_id': cls.high.id,
        })

    def _new_alert(self, **extra):
        vals = {
            'name': 'Cron Test Alert',
            'rule_id': self.rule.id,
            'alert_type_id': self.info_type.id,
            'severity_id': self.medium.id,
            'assigned_user_id': self.env.user.id,
            'channel_ids': [(6, 0, [self.in_app.id])],
        }
        vals.update(extra)
        return self.Alert.create(vals)

    def test_01_due_reminder_is_rescheduled(self):
        now = fields.Datetime.now()
        alert = self._new_alert(next_reminder_datetime=now - timedelta(minutes=1))
        self.env['alertone.alert']._cron_process_reminders()
        alert.invalidate_recordset()
        self.assertTrue(alert.next_reminder_datetime)
        self.assertGreater(alert.next_reminder_datetime, now)
        self.assertTrue(alert.history_ids.filtered(lambda h: h.event_type == 'reminder_sent'))

    def test_02_due_escalation_is_applied(self):
        alert = self._new_alert(due_datetime=fields.Datetime.now() - timedelta(minutes=1))
        self.env['alertone.alert']._cron_process_escalations()
        alert.invalidate_recordset()
        self.assertEqual(alert.state, 'escalated')
        self.assertEqual(alert.escalation_level, 1)
        self.assertEqual(alert.severity_id, self.high)

    def test_03_expired_alert_is_closed(self):
        alert = self._new_alert(expires_at=fields.Datetime.now() - timedelta(minutes=1))
        self.env['alertone.alert']._cron_expire_alerts()
        alert.invalidate_recordset()
        self.assertEqual(alert.state, 'expired')
        self.assertTrue(alert.is_closed)

    def test_04_date_rule_evaluation_is_idempotent(self):
        source = self.env['res.partner'].create({'name': 'Date Rule Source'})
        model = self.env['ir.model']._get('res.partner')
        create_date_field = self.env['ir.model.fields']._get('res.partner', 'create_date')
        rule = self.Rule.create({
            'name': 'Date Evaluation Rule',
            'code': 'TEST_DATE_EVAL_RULE',
            'alert_type_id': self.info_type.id,
            'default_severity_id': self.medium.id,
            'trigger_type': 'date',
            'model_id': model.id,
            'date_field_id': create_date_field.id,
            'domain_expression': "[('id', '=', %d)]" % source.id,
            'assigned_user_id': self.env.user.id,
            'recipient_channel_ids': [(6, 0, [self.in_app.id])],
            'evaluation_interval_minutes': 1,
        })
        rule._evaluate_rule()
        first = self.env['alertone.alert'].search([
            ('rule_id', '=', rule.id),
            ('res_model', '=', 'res.partner'),
            ('res_id', '=', source.id),
        ])
        self.assertEqual(len(first), 1)

        rule.write({'next_evaluation_at': False, 'evaluation_cursor_id': 0})
        rule._evaluate_rule()
        second = self.env['alertone.alert'].search([
            ('rule_id', '=', rule.id),
            ('res_model', '=', 'res.partner'),
            ('res_id', '=', source.id),
        ])
        self.assertEqual(len(second), 1)
