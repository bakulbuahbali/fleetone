
from odoo.tests import TransactionCase, tagged
from odoo.exceptions import ValidationError


@tagged('post_install', '-at_install', 'fleetone_fo_batch')
class TestFOBatchDriver(TransactionCase):
    def setUp(self):
        super().setUp()
        self.unit = self.env['fleet.vehicle'].with_context(fleetone_vehicle_master_action=True).create({
            'fleetone_unit_id': 'FO-DRIVER', 'company_id': self.env.company.id})
        self.partner = self.env['res.partner'].create({'name': 'FO Driver Contact'})
        self.driver = self.env['fleetone.driver'].create({
            'name': 'FO Driver', 'partner_id': self.partner.id, 'company_id': self.env.company.id})
        self.driver.action_activate()

    def test_current_driver_bridge_and_invalid_contact(self):
        self.unit.fleetone_driver_id = self.driver
        self.assertEqual(self.unit.driver_id, self.partner)
        vendor = self.env['res.partner'].create({'name': 'Not a Driver'})
        with self.assertRaises(ValidationError):
            self.unit.write({'driver_id': vendor.id})
        self.assertEqual(self.unit.driver_id, self.partner)

    def test_future_driver_does_not_change_current(self):
        self.unit.fleetone_future_driver_id = self.driver
        self.assertEqual(self.unit.future_driver_id, self.partner)
        self.assertFalse(self.unit.driver_id)
        self.unit.action_accept_driver_change()
        self.assertEqual(self.unit.driver_id, self.partner)
        self.assertFalse(self.unit.future_driver_id)

    def test_non_driver_cannot_be_future_driver(self):
        mechanic = self.env['fleetone.driver'].create({
            'name': 'FO Mechanic', 'is_driver': False, 'is_mechanic': True,
            'partner_id': self.env['res.partner'].create({'name': 'FO Mechanic Contact'}).id})
        mechanic.action_activate()
        with self.assertRaises(ValidationError), self.env.cr.savepoint():
            self.unit.fleetone_future_driver_id = mechanic

    def test_unrelated_historical_write_does_not_revalidate_driver(self):
        self.unit.fleetone_driver_id = self.driver
        self.driver.write({'active': False})
        self.unit.write({'fleetone_vehicle_lifecycle_note': 'Historical note'})
        self.assertEqual(self.unit.driver_id, self.partner)

