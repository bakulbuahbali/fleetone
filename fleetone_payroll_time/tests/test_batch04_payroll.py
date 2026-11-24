# -*- coding: utf-8 -*-
from odoo import Command, fields
from odoo.tests import tagged
from .common import PayrollTimeCase

@tagged('post_install', '-at_install', 'fleetone_batch04')
class TestBatch04Payroll(PayrollTimeCase):
    def test_closed_completed_basis_excludes_reopened_labor(self):
        self.driver.action_activate()
        company = self.env.company
        unit = self.env['fleet.vehicle'].with_context(fleetone_vehicle_master_action=True).create({'fleetone_unit_id': 'B04PAYROLL', 'company_id': company.id})
        location = self.env['fleetone.location'].create({'code': 'B04PAYROLL', 'name': 'Payroll Shop', 'company_id': company.id})
        code = self.env['fleetone.pm.repair.code'].create({'code': 'B04PAYROLL', 'name': 'Payroll Repair', 'company_id': company.id})
        order = self.env['fleetone.repair.order'].create({'vehicle_id': unit.id, 'company_id': company.id,
            'repair_type': 'inside', 'location_id': location.id, 'job_ids': [Command.create({'repair_code_id': code.id})]})
        self.env['fleetone.repair.labor'].create({'job_id': order.job_ids.id, 'mechanic_id': self.driver.id, 'hours': 2, 'work_date': self.line.work_date})
        self.assertEqual(self.period._productivity_values()[0]['repair_hours'], 0)
        order.with_context(fleetone_skip_tickler_prompt=True).action_open()
        order.job_ids.action_mark_completed()
        wizard = self.env['fleetone.repair.close.wizard'].create({'repair_order_id': order.id, 'close_datetime': fields.Datetime.now(),
            'complete_pm': False, 'resolve_ticklers': False, 'post_meter_reading': False})
        order._close_from_wizard(wizard)
        self.assertEqual(self.period._productivity_values()[0]['repair_hours'], 2)
        reopen = self.env['fleetone.repair.reopen.wizard'].create({'repair_order_id': order.id, 'reason': 'Correction'})
        order._reopen_from_wizard(reopen)
        self.assertEqual(self.period._productivity_values()[0]['repair_hours'], 0)
