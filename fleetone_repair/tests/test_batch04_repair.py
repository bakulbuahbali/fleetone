

# -*- coding: utf-8 -*-
from datetime import timedelta
from odoo import Command, fields
from odoo.tests import tagged
from odoo.tests.common import TransactionCase
from odoo.exceptions import AccessError

@tagged('post_install', '-at_install', 'fleetone_batch04')
class TestBatch04Repair(TransactionCase):
    def test_vendor_fixed_amount_without_fake_hours(self):
        line = self.env['fleetone.repair.labor'].new({'work_type': 'vendor', 'amount_mode': 'fixed', 'fixed_amount': 1234, 'hours': 0, 'rate': 999})
        line._compute_amount()
        self.assertEqual(line.amount, 1234)

    def test_returned_parts_have_no_net_cost_or_markup(self):
        line = self.env['fleetone.repair.part'].new({'quantity': 2, 'unit_cost': 100, 'freight_cost': 20, 'markup_percent': 10, 'state': 'returned'})
        line._compute_subtotal()
        self.assertEqual(line.subtotal, 0)
        self.assertEqual(line.charge_amount, 0)

    def test_part_charge_does_not_change_inventory_cost(self):
        line = self.env['fleetone.repair.part'].new({'quantity': 2, 'unit_cost': 100, 'freight_cost': 20, 'markup_percent': 10, 'state': 'issued'})
        line._compute_subtotal()
        self.assertEqual(line.inventory_cost, 200)
        self.assertEqual(line.subtotal, 220)
        self.assertAlmostEqual(line.charge_amount, 242)

    def test_actual_completion_and_reopen_preserve_service_identity(self):
        company = self.env.company
        company.fleetone_ro_update_logging = False
        unit = self.env['fleet.vehicle'].with_context(fleetone_vehicle_master_action=True).create({'fleetone_unit_id': 'B04ROUNIT', 'company_id': company.id})
        location = self.env['fleetone.location'].create({'code': 'B04SHOP', 'name': 'Batch 04 Shop', 'company_id': company.id})
        code = self.env['fleetone.pm.repair.code'].create({'code': 'B04JOB', 'name': 'Batch 04 Repair', 'company_id': company.id})
        opening = fields.Datetime.now() - timedelta(hours=4)
        actual = fields.Datetime.now() - timedelta(hours=1)
        order = self.env['fleetone.repair.order'].create({'vehicle_id': unit.id, 'company_id': company.id,
            'repair_type': 'inside', 'location_id': location.id, 'open_date': opening,
            'job_ids': [Command.create({'repair_code_id': code.id})]})
        self.assertEqual(order.job_ids.repair_location_id, location)
        order.with_context(fleetone_skip_tickler_prompt=True).action_open()
        order.job_ids.action_mark_completed()
        wizard = self.env['fleetone.repair.close.wizard'].create({'repair_order_id': order.id,
            'close_datetime': actual, 'actual_downtime_hours': 1.5,
            'complete_pm': False, 'resolve_ticklers': False, 'post_meter_reading': False})
        order._close_from_wizard(wizard)
        self.assertEqual(order.close_date, actual)
        self.assertEqual(order.actual_downtime_hours, 1.5)
        self.assertTrue(order.downtime_recorded)
        self.assertEqual(order.update_log_count, 0)
        with self.assertRaises(AccessError):
            order.write({'actual_downtime_hours': 2})
        reopen = self.env['fleetone.repair.reopen.wizard'].create({'repair_order_id': order.id, 'reason': 'Correct cost'})
        order._reopen_from_wizard(reopen)
        order._close_from_wizard(wizard)
        self.assertEqual(order.first_service_completed_at, actual)


