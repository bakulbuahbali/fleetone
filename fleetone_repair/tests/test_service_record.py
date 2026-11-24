

from datetime import timedelta
from odoo import fields, Command
from odoo.tests import TransactionCase, tagged
from odoo.exceptions import AccessError

@tagged('post_install', '-at_install', 'fleetone_oil_service')
class TestServiceRecord(TransactionCase):
    def test_direct_history_create_is_blocked(self):
        with self.assertRaises(AccessError):
            self.env['fleetone.repair.service.record'].create({})

    def test_other_cost_is_in_job_and_order_totals(self):
        unit = self.env['fleet.vehicle'].with_context(fleetone_vehicle_master_action=True).create({
            'fleetone_unit_id': 'OILCOSTTEST', 'company_id': self.env.company.id})
        shop = self.env['fleetone.location'].create({'code': 'OILCOSTSHOP', 'name': 'Oil Test Shop', 'company_id': self.env.company.id})
        code = self.env['fleetone.pm.repair.code'].create({'code': 'OILCOSTJOB', 'name': 'Oil Test Job', 'company_id': self.env.company.id})
        ro = self.env['fleetone.repair.order'].create({'vehicle_id': unit.id, 'company_id': self.env.company.id,
            'location_id': shop.id, 'open_date': fields.Datetime.now() - timedelta(hours=1),
            'job_ids': [Command.create({'repair_code_id': code.id, 'service_other_cost': 25000,
                'service_other_cost_reference': 'Internal disposal cost evidence.'})]})
        self.assertEqual(ro.job_ids.total_amount, 25000)
        self.assertEqual(ro.total_amount, 25000)

    def test_history_model_is_immutable(self):
        history = self.env['fleetone.repair.service.record']
        with self.assertRaises(AccessError):history.write({'reference': 'Changed'})
        with self.assertRaises(AccessError):history.unlink()


