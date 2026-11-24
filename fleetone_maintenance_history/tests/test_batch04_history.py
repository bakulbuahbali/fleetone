# -*- coding: utf-8 -*-
from odoo import Command
from odoo.tests import tagged
from odoo.tests.common import TransactionCase

@tagged('post_install', '-at_install', 'fleetone_batch04')
class TestBatch04History(TransactionCase):
    def test_canonical_assembly_and_live_unit_identity(self):
        company = self.env.company
        unit = self.env['fleet.vehicle'].with_context(fleetone_vehicle_master_action=True).create({'fleetone_unit_id': 'B04HISTOLD', 'company_id': company.id})
        location = self.env['fleetone.location'].create({'code': 'B04HISTORY', 'name': 'History Shop', 'company_id': company.id})
        assembly = self.env['fleetone.assembly.code'].create({'code': 'B04ENGINE', 'name': 'Engine', 'company_id': company.id})
        code = self.env['fleetone.pm.repair.code'].create({'code': 'B04HISTORY', 'name': 'History Repair', 'company_id': company.id, 'assembly_code_id': assembly.id})
        order = self.env['fleetone.repair.order'].create({'vehicle_id': unit.id, 'company_id': company.id,
            'repair_type': 'inside', 'location_id': location.id, 'job_ids': [Command.create({'repair_code_id': code.id})]})
        history = self.env['fleetone.maintenance.history'].sync_from_repair_orders(order)
        self.assertIn(assembly, history.assembly_ids)
        self.assertEqual(history.job_line_ids.assembly_code_id, assembly)
        unit.write({'fleetone_unit_id': 'B04HISTNEW'})
        self.assertEqual(history.current_unit_id, 'B04HISTNEW')
        self.assertEqual(history.unit_id_snapshot, 'B04HISTOLD')
        history = self.env['fleetone.maintenance.history'].sync_from_repair_orders(order)
        self.assertEqual(history.unit_id_snapshot, 'B04HISTOLD')
