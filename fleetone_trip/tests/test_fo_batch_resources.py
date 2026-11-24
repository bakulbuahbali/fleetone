


from odoo import Command
from odoo.tests import TransactionCase, tagged
from odoo.exceptions import AccessError


@tagged('post_install', '-at_install', 'fleetone_fo_batch')
class TestFOBatchTripResources(TransactionCase):
    def setUp(self):
        super().setUp()
        self.unit = self.env['fleet.vehicle'].with_context(fleetone_vehicle_master_action=True).create({
            'fleetone_unit_id': 'FO-DEFAULT', 'company_id': self.env.company.id})
        self.driver = self.new_driver('Default')
        self.other = self.new_driver('Replacement')
        self.unit.fleetone_driver_id = self.driver

    def new_driver(self, suffix):
        driver = self.env['fleetone.driver'].create({'name': 'FO ' + suffix,
            'partner_id': self.env['res.partner'].create({'name': 'FO Contact ' + suffix}).id})
        driver.action_activate()
        return driver

    def test_create_defaults_driver_and_keeps_explicit_replacement(self):
        first = self.env['fleetone.trip'].create({'title': 'Default', 'vehicle_id': self.unit.id})
        self.assertEqual(first.driver_id, self.driver)
        second = self.env['fleetone.trip'].create({'title': 'Replacement', 'vehicle_id': self.unit.id, 'driver_id': self.other.id})
        self.assertEqual(second.driver_id, self.other)
        self.assertEqual(self.unit.fleetone_driver_id, self.driver)
        self.unit.fleetone_driver_id = self.other
        self.assertEqual(first.driver_id, self.driver)

    def test_onchange_fills_driver_without_changing_master(self):
        trip = self.env['fleetone.trip'].new({'vehicle_id': self.unit.id, 'company_id': self.env.company.id})
        trip._onchange_vehicle_default_driver()
        self.assertEqual(trip.driver_id, self.driver)

    def test_gate_officer_cannot_create_or_directly_edit_trip(self):
        officer = self.env['res.users'].create({'name': 'FO Gate Officer', 'login': 'fo-gate-officer-test',
            'company_id': self.env.company.id, 'company_ids': [Command.set([self.env.company.id])],
            'group_ids': [Command.set([self.env.ref('fleetone_trip.group_fleetone_gate_officer').id])]})
        trip = self.env['fleetone.trip'].create({'title': 'Guarded', 'vehicle_id': self.unit.id})
        self.assertFalse(officer.has_group('fleetone_trip.group_fleetone_trip_user'))
        with self.assertRaises(AccessError), self.env.cr.savepoint():
            trip.with_user(officer).write({'title': 'Unauthorized'})
        with self.assertRaises(AccessError), self.env.cr.savepoint():
            self.env['fleetone.trip'].with_user(officer).create({'title': 'Unauthorized', 'vehicle_id': self.unit.id, 'driver_id': self.driver.id})



