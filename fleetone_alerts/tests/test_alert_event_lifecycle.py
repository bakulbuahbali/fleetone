# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.addons.fleetone_alerts.models.common import internal_context
from .common import AlertsCase


class TestAlertEventLifecycle(AlertsCase):
    def test_01_direct_create_blocked(self):
        with self.assertRaises(AccessError):
            self.env['fleetone.alert.event'].create({'title':'Bad'})

    def test_02_internal_create_assigns_reference(self):
        event=self.make_event('2')
        self.assertTrue(event.name)
        self.assertEqual(event.state,'open')

    def test_03_acknowledge(self):
        event=self.make_event('3'); event._acknowledge('Reviewed')
        self.assertEqual(event.state,'acknowledged')
        self.assertEqual(event.acknowledgement_note,'Reviewed')

    def test_04_ack_requires_note(self):
        event=self.make_event('4')
        with self.assertRaises(ValidationError): event._acknowledge('')

    def test_05_resolve(self):
        event=self.make_event('5'); event._resolve('Fixed')
        self.assertEqual(event.state,'resolved')
        self.assertEqual(event.resolution_note,'Fixed')

    def test_06_resolve_requires_note(self):
        event=self.make_event('6')
        with self.assertRaises(ValidationError): event._resolve('')

    def test_07_dismiss(self):
        event=self.make_event('7'); event._dismiss('Duplicate external signal')
        self.assertEqual(event.state,'dismissed')

    def test_08_reopen_resolved(self):
        event=self.make_event('8'); event._resolve('Fixed'); event.action_reopen()
        self.assertEqual(event.state,'open')
        self.assertFalse(event.resolved_at)

    def test_09_reopen_open_rejected(self):
        event=self.make_event('9')
        with self.assertRaises(UserError): event.action_reopen()

    def test_10_protected_direct_write_blocked(self):
        event=self.make_event('10')
        with self.assertRaises(AccessError): event.write({'state':'resolved'})

    def test_11_ownership_direct_write_allowed(self):
        event=self.make_event('11'); event.write({'owner_user_id':self.user.id})
        self.assertEqual(event.owner_user_id,self.user)

    def test_12_unlink_blocked(self):
        event=self.make_event('12')
        with self.assertRaises(AccessError): event.unlink()

    def test_13_delivery_is_immutable(self):
        event=self.make_event('13')
        delivery=self.env['fleetone.alert.delivery'].sudo().with_context(**internal_context()).create({'event_id':event.id,'channel_id':self.channel.id,'state':'sent'})
        with self.assertRaises(AccessError): delivery.write({'message':'x'})

    def test_14_event_navigation_actions(self):
        event=self.make_event('14')
        self.assertEqual(event.action_open_rule()['res_model'],'fleetone.alert.rule')
        self.assertEqual(event.action_view_deliveries()['res_model'],'fleetone.alert.delivery')

