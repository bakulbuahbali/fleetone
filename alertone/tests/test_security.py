from odoo import Command
from odoo.exceptions import AccessError
from odoo.tests.common import TransactionCase


class TestAlertOneSecurity(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.alert_user = cls.env['res.users'].create({
            'name': 'AlertOne Security User',
            'login': 'alertone_security_user',
            'email': 'alertone-security@example.com',
            'group_ids': [
                Command.link(cls.env.ref('base.group_user').id),
                Command.link(cls.env.ref('alertone.group_alertone_user').id),
            ],
        })
        cls.alert_manager = cls.env['res.users'].create({
            'name': 'AlertOne Security Manager',
            'login': 'alertone_security_manager',
            'email': 'alertone-security-manager@example.com',
            'group_ids': [
                Command.link(cls.env.ref('base.group_user').id),
                Command.link(cls.env.ref('alertone.group_alertone_manager').id),
            ],
        })
        cls.rule = cls.env['alertone.alert.rule'].create({
            'name': 'Security Test Rule',
            'code': 'TEST_SECURITY_RULE',
            'alert_type_id': cls.env.ref('alertone.type_operational').id,
            'default_severity_id': cls.env.ref('alertone.severity_medium').id,
            'trigger_type': 'manual',
            'assigned_user_id': cls.alert_user.id,
            'recipient_channel_ids': [(6, 0, [cls.env.ref('alertone.channel_in_app').id])],
        })
        cls.alert = cls.env['alertone.alert'].with_context(alertone_skip_notifications=True).create({
            'name': 'Security Test Alert',
            'rule_id': cls.rule.id,
            'alert_type_id': cls.rule.alert_type_id.id,
            'severity_id': cls.rule.default_severity_id.id,
            'assigned_user_id': cls.alert_user.id,
            'owner_user_id': cls.alert_user.id,
            'channel_ids': [(6, 0, [cls.env.ref('alertone.channel_in_app').id])],
        })

    def test_01_user_cannot_directly_edit_alert(self):
        alert = self.alert.with_user(self.alert_user)
        with self.assertRaises(AccessError):
            alert.write({'name': 'Unauthorized direct edit'})

    def test_02_assigned_user_can_acknowledge_through_guarded_action(self):
        alert = self.alert.with_user(self.alert_user)
        alert.action_acknowledge()
        self.assertEqual(alert.state, 'acknowledged')
        self.assertEqual(alert.acknowledged_by, self.alert_user)


    def test_03_user_cannot_create_manual_alert(self):
        with self.assertRaises(AccessError):
            self.env['alertone.alert'].with_user(self.alert_user).create({
                'name': 'Unauthorized Manual Alert',
                'alert_type_id': self.rule.alert_type_id.id,
                'severity_id': self.rule.default_severity_id.id,
            })

    def test_04_manager_can_override_severity_through_guarded_action(self):
        alert = self.alert.with_user(self.alert_manager)
        critical = self.env.ref('alertone.severity_critical')
        alert._change_severity(critical, 'Security test override')
        self.assertEqual(alert.severity_id, critical)
        self.assertTrue(alert.history_ids.filtered(lambda h: h.event_type == 'severity_changed'))
