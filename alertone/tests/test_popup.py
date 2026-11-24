from unittest.mock import patch

from odoo import Command
from odoo.addons.bus.models.bus import BusBus
from odoo.tests.common import TransactionCase


class TestAlertOnePopup(TransactionCase):

    def _make_alert(self, severity_xmlid='alertone.severity_medium', **extra):
        vals = {
            'name': 'Popup automated test',
            'alert_type_id': self.env.ref('alertone.type_system').id,
            'severity_id': self.env.ref(severity_xmlid).id,
            'assigned_user_id': self.env.user.id,
            'owner_user_id': self.env.user.id,
        }
        vals.update(extra)
        return self.env['alertone.alert'].with_context(alertone_skip_notifications=True).create(vals)

    def test_popup_default_is_enabled_when_parameter_never_saved(self):
        icp = self.env['ir.config_parameter'].sudo()
        icp.search([('key', '=', 'alertone.enable_popup')]).unlink()
        alert = self._make_alert()
        self.assertTrue(alert._config_bool('alertone.enable_popup', True))

    def test_popup_can_be_explicitly_disabled(self):
        icp = self.env['ir.config_parameter'].sudo()
        icp.set_param('alertone.enable_popup', 'False')
        alert = self._make_alert()
        self.assertFalse(alert._config_bool('alertone.enable_popup', True))

    def test_popup_channel_dispatches_interactive_alertone_event(self):
        popup = self.env.ref('alertone.channel_popup')
        partner = self.env.user.partner_id

        with patch.object(BusBus, '_sendone', autospec=True) as mocked_sendone:
            alert = self.env['alertone.alert'].create({
                'name': 'Popup automated test',
                'alert_type_id': self.env.ref('alertone.type_system').id,
                'severity_id': self.env.ref('alertone.severity_high').id,
                'assigned_user_id': self.env.user.id,
                'owner_user_id': self.env.user.id,
                'direct_recipient_partner_ids': [Command.set([partner.id])],
                'channel_ids': [Command.set([popup.id])],
                'alert_message': 'The popup channel must use the AlertOne interactive bus event.',
            })

        self.assertTrue(mocked_sendone.called)
        args = mocked_sendone.call_args.args
        self.assertEqual(args[2], 'alertone_popup')
        payload = args[3]
        self.assertEqual(payload['alert_id'], alert.id)
        self.assertEqual(payload['type'], 'warning')
        self.assertTrue(payload['sticky'])
        self.assertIn('Popup automated test', payload['message'])
        self.assertTrue(payload['actions']['open'])
        self.assertTrue(payload['actions']['acknowledge'])
        self.assertTrue(payload['actions']['snooze'])
        self.assertTrue(payload['actions']['close'])

        delivery = alert.delivery_ids.filtered(lambda d: d.channel_id == popup)
        self.assertEqual(len(delivery), 1)
        self.assertEqual(delivery.state, 'delivered')
        self.assertIn('alertone_popup', delivery.external_ref)

    def test_critical_popup_is_danger_sticky_and_not_snoozable(self):
        alert = self._make_alert('alertone.severity_critical')
        payload = alert._popup_notification_payload('reminder', user=self.env.user)
        self.assertEqual(payload['type'], 'danger')
        self.assertTrue(payload['sticky'])
        self.assertTrue(payload['actions']['acknowledge'])
        self.assertFalse(payload['actions']['snooze'])

    def test_medium_popup_has_acknowledge_and_snooze(self):
        alert = self._make_alert('alertone.severity_medium')
        payload = alert._popup_notification_payload('reminder', user=self.env.user)
        self.assertEqual(payload['type'], 'warning')
        self.assertTrue(payload['sticky'])
        self.assertTrue(payload['actions']['open'])
        self.assertTrue(payload['actions']['acknowledge'])
        self.assertTrue(payload['actions']['snooze'])
        self.assertTrue(payload['actions']['close'])

    def test_info_popup_is_read_only_except_open_and_close(self):
        alert = self._make_alert('alertone.severity_info')
        payload = alert._popup_notification_payload('reminder', user=self.env.user)
        self.assertEqual(payload['type'], 'info')
        self.assertTrue(payload['sticky'])
        self.assertTrue(payload['actions']['open'])
        self.assertFalse(payload['actions']['acknowledge'])
        self.assertFalse(payload['actions']['snooze'])
        self.assertTrue(payload['actions']['close'])

    def test_manager_can_receive_dismiss_action_for_open_alert(self):
        alert = self._make_alert('alertone.severity_medium')
        payload = alert._popup_notification_payload('reminder', user=self.env.user)
        if self.env.user.has_group('alertone.group_alertone_manager'):
            self.assertTrue(payload['actions']['dismiss'])

    def test_resolved_popup_has_no_lifecycle_buttons(self):
        alert = self._make_alert('alertone.severity_high')
        alert.sudo().write({'state': 'resolved'})
        payload = alert._popup_notification_payload('resolve', user=self.env.user)
        self.assertEqual(payload['type'], 'success')
        self.assertTrue(payload['sticky'])
        self.assertFalse(payload['actions']['acknowledge'])
        self.assertFalse(payload['actions']['snooze'])
        self.assertFalse(payload['actions']['dismiss'])


    def test_all_interactive_popup_profiles_are_sticky(self):
        for severity_xmlid in (
            'alertone.severity_info',
            'alertone.severity_low',
            'alertone.severity_medium',
            'alertone.severity_high',
            'alertone.severity_critical',
        ):
            alert = self._make_alert(severity_xmlid)
            for event in ('create', 'reminder', 'escalate', 'resolve', 'reopen'):
                payload = alert._popup_notification_payload(event, user=self.env.user)
                self.assertTrue(
                    payload['sticky'],
                    f'Interactive popup must be sticky for {severity_xmlid}/{event}',
                )

    def test_popup_wizard_actions_expose_explicit_views(self):
        alert = self._make_alert('alertone.severity_medium')
        snooze_action = alert.action_open_snooze_wizard()
        self.assertEqual(snooze_action['views'], [(False, 'form')])

        if self.env.user.has_group('alertone.group_alertone_manager'):
            dismiss_action = alert.action_open_dismiss_wizard()
            self.assertEqual(dismiss_action['views'], [(False, 'form')])
