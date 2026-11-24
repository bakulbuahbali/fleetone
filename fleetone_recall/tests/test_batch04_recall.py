# -*- coding: utf-8 -*-
from odoo import Command
from odoo.tests import tagged
from odoo.tests.common import TransactionCase
from odoo.exceptions import AccessError

@tagged('post_install', '-at_install', 'fleetone_batch04')
class TestBatch04Recall(TransactionCase):
    def test_generation_retry_reuses_action_and_seals_scope(self):
        company = self.env.company
        location = self.env['fleetone.location'].create({'code': 'B04RECALL', 'name': 'Recall Shop', 'company_id': company.id})
        unit = self.env['fleet.vehicle'].with_context(fleetone_vehicle_master_action=True).create({'fleetone_unit_id': 'B04RECALL',
            'company_id': company.id, 'fleetone_location_id': location.id})
        code = self.env['fleetone.pm.repair.code'].create({'code': 'B04RECALL', 'name': 'Recall Repair', 'company_id': company.id})
        campaign = self.env['fleetone.recall.campaign'].create({'subject': 'Batch 04 Campaign', 'company_id': company.id,
            'manufacturer_id': unit.model_id.brand_id.id, 'model_id': unit.model_id.id, 'repair_code_id': code.id,
            'instructions': 'Inspect component', 'action_type': 'repair_order',
            'unit_line_ids': [Command.create({'vehicle_id': unit.id})]})
        campaign.action_mark_ready()
        wizard = self.env['fleetone.recall.create.actions.wizard'].create({'campaign_id': campaign.id,
            'repair_type': 'inside', 'open_after_generation': True, 'line_ids': [Command.set(campaign.unit_line_ids.ids)]})
        first = wizard.action_generate()
        second = wizard.action_generate()
        self.assertEqual(first['res_id'], second['res_id'])
        self.assertTrue(campaign.generation_sealed)
        self.assertNotEqual(campaign.state, 'closed')
        with self.assertRaises(AccessError):
            campaign.write({'instructions': 'Changed scope'})
