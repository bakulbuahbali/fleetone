



# -*- coding: utf-8 -*-
from odoo import Command
from odoo.tests import tagged
from odoo.tests.common import TransactionCase
from odoo.exceptions import ValidationError

@tagged('post_install', '-at_install', 'fleetone_batch04')
class TestBatch04Inspection(TransactionCase):
    def _template(self):
        return self.env['fleetone.trip.inspection.template'].create({'name':'Meter inspection','code':'B04-METER','inspection_type':'both',
            'line_ids':[(0,0,{'name':'Brakes','required':True,'di_route':'manual'})]})

    def test_standalone_inspection_posts_two_meters_once(self):
        unit = self.env['fleet.vehicle'].with_context(fleetone_vehicle_master_action=True).create({'fleetone_unit_id': 'B04INSPECT', 'company_id': self.env.company.id})
        self.env['fleetone.vehicle.meter'].create([
            {'name': 'Distance', 'vehicle_id': unit.id, 'meter_type': 'odometer', 'uom': unit.odometer_unit},
            {'name': 'Hours', 'vehicle_id': unit.id, 'meter_type': 'hours', 'uom': 'hours'}])
        inspection = self.env['fleetone.trip.inspection'].create({'vehicle_id': unit.id,
            'post_odometer': True, 'post_hour_meter': True, 'odometer': 100, 'hour_meter': 5,
            'template_id':self._template().id,'di_confirmed':True})
        self.assertFalse(inspection.trip_id)
        inspection.line_ids.write({"result":"pass"})
        inspection.action_post()
        first_ids = inspection.meter_reading_ids.ids
        inspection.action_post()
        self.assertEqual(inspection.meter_reading_ids.ids, first_ids)
        self.assertEqual(len(first_ids), 2)
        self.assertEqual(inspection.state, 'posted')
        self.assertTrue(all(r.state == 'posted' for r in inspection.meter_reading_ids))

    def test_missing_meter_rolls_back_post_and_keeps_draft(self):
        unit = self.env['fleet.vehicle'].with_context(fleetone_vehicle_master_action=True).create({'fleetone_unit_id': 'B04NOMETER', 'company_id': self.env.company.id})
        inspection = self.env['fleetone.trip.inspection'].create({'vehicle_id': unit.id, 'post_hour_meter': True,
            'hour_meter': 5, 'template_id':self._template().id,'di_confirmed':True})
        inspection.line_ids.write({'result':'pass'})
        with self.assertRaises(ValidationError), self.cr.savepoint():
            inspection.action_post()
        self.assertEqual(inspection.state, 'draft')
        self.assertFalse(inspection.meter_reading_ids)




