from odoo.tests.common import TransactionCase


class TestAlertOneRecipientGroup(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.p1 = cls.env['res.partner'].create({'name': 'Recipient A', 'email': 'a@example.com'})
        cls.p2 = cls.env['res.partner'].create({'name': 'Recipient B', 'email': 'b@example.com'})
        cls.p3 = cls.env['res.partner'].create({'name': 'Recipient C', 'email': 'c@example.com'})
        in_app = cls.env.ref('alertone.channel_in_app')
        cls.g1 = cls.env['alertone.recipient.group'].create({
            'name': 'Group A', 'code': 'TEST_GROUP_A',
            'member_partner_ids': [(6, 0, [cls.p1.id, cls.p2.id])],
            'default_channel_ids': [(6, 0, [in_app.id])],
        })
        cls.g2 = cls.env['alertone.recipient.group'].create({
            'name': 'Group B', 'code': 'TEST_GROUP_B',
            'member_partner_ids': [(6, 0, [cls.p2.id, cls.p3.id])],
            'default_channel_ids': [(6, 0, [in_app.id])],
        })
        cls.rule = cls.env['alertone.alert.rule'].create({
            'name': 'Recipient Test Rule', 'code': 'TEST_RECIPIENT_RULE',
            'alert_type_id': cls.env.ref('alertone.type_information').id,
            'default_severity_id': cls.env.ref('alertone.severity_info').id,
            'trigger_type': 'manual',
            'assigned_user_id': cls.env.user.id,
            'recipient_group_ids': [(6, 0, [cls.g1.id, cls.g2.id])],
            'recipient_channel_ids': [(6, 0, [in_app.id])],
        })

    def test_01_expansion_and_deduplication(self):
        source = self.env['res.partner'].create({'name': 'Recipient Test Source'})
        alert = self.env['alertone.alert'].with_context(alertone_skip_notifications=True).create_from_source(
            'TEST_RECIPIENT_RULE', source, dedup_key='TEST:RECIPIENT:1'
        )
        expected = {self.p1.id, self.p2.id, self.p3.id}
        self.assertEqual(set(alert.recipient_partner_ids.ids), expected)

    def test_02_snapshot_is_stable_until_refresh(self):
        source = self.env['res.partner'].create({'name': 'Snapshot Source'})
        alert = self.env['alertone.alert'].with_context(alertone_skip_notifications=True).create_from_source(
            'TEST_RECIPIENT_RULE', source, dedup_key='TEST:RECIPIENT:2'
        )
        p4 = self.env['res.partner'].create({'name': 'Recipient D'})
        self.g1.member_partner_ids = [(4, p4.id)]

        # Existing alert remains an audit snapshot even if notifications are
        # processed again after group membership changes.
        alert._send_notifications('reminder', event_key='snapshot-stability')
        self.assertNotIn(p4, alert.recipient_partner_ids)
        delivery = self.env['alertone.delivery'].search([
            ('alert_id', '=', alert.id),
            ('partner_id', '=', self.p1.id),
            ('event', '=', 'reminder'),
        ], limit=1)
        self.assertEqual(delivery.state, 'skipped')

        alert.action_refresh_recipients()
        self.assertIn(p4, alert.recipient_partner_ids)


    def test_03_new_alert_uses_latest_membership(self):
        p4 = self.env['res.partner'].create({'name': 'Recipient Latest'})
        self.g2.member_partner_ids = [(4, p4.id)]
        source = self.env['res.partner'].create({'name': 'Latest Membership Source'})
        alert = self.env['alertone.alert'].with_context(alertone_skip_notifications=True).create_from_source(
            'TEST_RECIPIENT_RULE', source, dedup_key='TEST:RECIPIENT:3'
        )
        self.assertIn(p4, alert.recipient_partner_ids)

    def test_04_escalation_add_does_not_reexpand_old_group(self):
        source = self.env['res.partner'].create({'name': 'Escalation Recipient Source'})
        alert = self.env['alertone.alert'].with_context(alertone_skip_notifications=True).create_from_source(
            'TEST_RECIPIENT_RULE', source, dedup_key='TEST:RECIPIENT:4'
        )
        original_snapshot = set(alert.recipient_partner_ids.ids)

        late_member = self.env['res.partner'].create({'name': 'Late Old Group Member'})
        self.g1.member_partner_ids = [(4, late_member.id)]
        escalation_member = self.env['res.partner'].create({'name': 'Escalation Member'})
        escalation_group = self.env['alertone.recipient.group'].create({
            'name': 'Escalation Group',
            'code': 'TEST_ESCALATION_GROUP',
            'member_partner_ids': [(6, 0, [escalation_member.id])],
            'default_channel_ids': [(6, 0, [self.env.ref('alertone.channel_in_app').id])],
        })
        escalation = self.env['alertone.escalation.rule'].create({
            'name': 'Add Escalation Recipient',
            'rule_id': self.rule.id,
            'level': 1,
            'recipient_mode': 'add',
            'recipient_group_ids': [(6, 0, [escalation_group.id])],
        })
        alert._apply_escalation(escalation, reason='Test recipient escalation')
        self.assertNotIn(late_member.id, alert.recipient_partner_ids.ids)
        self.assertIn(escalation_member, alert.recipient_partner_ids)
        self.assertTrue(original_snapshot.issubset(set(alert.recipient_partner_ids.ids)))
