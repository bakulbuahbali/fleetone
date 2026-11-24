


from odoo import Command, fields
from odoo.tests import tagged
from odoo.exceptions import AccessError
from .test_trip_gate import TestTripGate


@tagged('post_install', '-at_install', 'fleetone_fo_batch')
class TestFOBatchGate(TestTripGate):
    """Uses the existing gate fixture; readiness is isolated in its parent fixture."""
    def officer(self, login):
        return self.env['res.users'].create({'name': login, 'login': login,
            'company_id': self.env.company.id, 'company_ids': [Command.set([self.env.company.id])],
            'group_ids': [Command.set([self.env.ref('fleetone_trip.group_fleetone_gate_officer').id])]})

    def test_different_shift_officers_preserve_actor_and_one_trip(self):
        first = self.officer('fo-security-a')
        second = self.officer('fo-security-b')
        Wizard = self.env['fleetone.trip.gate.operation.wizard']
        out = Wizard.with_user(first).create({'operation': 'out', 'company_id': self.env.company.id,
            'vehicle_id': self.unit.id, 'trip_id': self.trip.id,
            'event_datetime': fields.Datetime.now(), 'odometer': 100})
        out.action_confirm()
        out.action_mark_in_transit()
        incoming = Wizard.with_user(second).create({'operation': 'in', 'company_id': self.env.company.id,
            'vehicle_id': self.unit.id, 'trip_id': self.trip.id,
            'event_datetime': fields.Datetime.now(), 'odometer': 257, 'location_id': self.origin.id})
        incoming.action_confirm()
        self.assertEqual(self.trip.checkout_checkpoint_id.user_id, first)
        self.assertEqual(self.trip.checkin_checkpoint_id.user_id, second)
        self.assertEqual(len(self.trip.checkpoint_ids), 2)
        self.assertEqual(self.trip.actual_distance, 157)
        self.assertEqual(self.trip.operational_phase, 'checked_in')
        with self.assertRaises(AccessError), self.env.cr.savepoint():
            self.trip.with_user(second).action_review_complete()

    def test_fake_gate_context_does_not_grant_trip_write(self):
        officer = self.officer('fo-security-forged')
        with self.assertRaises(AccessError), self.env.cr.savepoint():
            self.trip.with_user(officer).with_context(_fleetone_gate_operation_token=True).write({'title': 'forged'})



