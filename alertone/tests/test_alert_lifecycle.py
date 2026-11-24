from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase


class TestAlertOneLifecycle(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Alert = cls.env['alertone.alert'].with_context(alertone_skip_notifications=True)
        cls.rule = cls.env['alertone.alert.rule'].create({
            'name': 'Lifecycle Rule',
            'code': 'TEST_LIFECYCLE_RULE',
            'alert_type_id': cls.env.ref('alertone.type_operational').id,
            'default_severity_id': cls.env.ref('alertone.severity_medium').id,
            'trigger_type': 'manual',
            'assigned_user_id': cls.env.user.id,
            'recipient_channel_ids': [(6, 0, [cls.env.ref('alertone.channel_in_app').id])],
        })

    def _new_alert(self):
        return self.Alert.create({
            'name': 'Lifecycle Test Alert',
            'rule_id': self.rule.id,
            'alert_type_id': self.rule.alert_type_id.id,
            'severity_id': self.rule.default_severity_id.id,
            'assigned_user_id': self.env.user.id,
            'channel_ids': [(6, 0, [self.env.ref('alertone.channel_in_app').id])],
        })

    def test_01_acknowledge(self):
        alert = self._new_alert()
        alert.action_acknowledge()
        self.assertEqual(alert.state, 'acknowledged')
        self.assertTrue(alert.acknowledged_at)

    def test_02_snooze_and_wake(self):
        alert = self._new_alert()
        alert._snooze(fields.Datetime.now() + timedelta(hours=1), 'Test snooze')
        self.assertEqual(alert.state, 'snoozed')
        alert.action_wake_now()
        self.assertEqual(alert.state, 'active')
        self.assertFalse(alert.snooze_until)

    def test_03_resolve_and_reopen(self):
        alert = self._new_alert()
        alert._resolve('Resolved by test')
        self.assertEqual(alert.state, 'resolved')
        alert.action_reopen()
        self.assertEqual(alert.state, 'active')

    def test_04_bridge_api_deduplication(self):
        partner = self.env['res.partner'].create({'name': 'Bridge Source'})
        first = self.env['alertone.alert'].with_context(alertone_skip_notifications=True).create_from_source(
            'TEST_LIFECYCLE_RULE', partner, dedup_key='TEST:BRIDGE:1'
        )
        second = self.env['alertone.alert'].with_context(alertone_skip_notifications=True).create_from_source(
            'TEST_LIFECYCLE_RULE', partner, dedup_key='TEST:BRIDGE:1'
        )
        self.assertEqual(first, second)
